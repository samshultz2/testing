"""Further Mathematics notes, part 2: Rational Functions, Indices and
Logarithmic Functions, Permutation and Combinations, Binomial Theorem,
Sequences and Series, Matrices and Linear Transformation."""

N = {}

N['Rational Functions'] = r"""
## What a rational function is
- A **rational function** is one polynomial divided by another: \( f(x) = \dfrac{P(x)}{Q(x)} \), \( Q(x) \neq 0 \).
- **Undefined** (not in the domain) where the denominator is zero. **Zeros** are where the numerator is zero (and the denominator is not).
- **Example:** For \( f(x) = \dfrac{2x - 3}{(x^2 - 1)(x + 2)} \), find where f is undefined and its zero.
  - **Solution:** \( (x - 1)(x + 1)(x + 2) = 0 \); numerator \( 2x - 3 = 0 \)
  - **Answer:** undefined at \( x = 1, -1, -2 \); zero at \( x = \tfrac32 \)
- **Operations:** add, subtract, multiply and divide like fractions — factorise first, use the LCM of the denominators, and cancel only common **factors**.
- **Example:** \( \dfrac{x + 3}{x^2 + 6x + 9} = \dfrac{x + 3}{(x + 3)^2} = \dfrac{1}{x + 3} \) (\( x \neq -3 \)).

## Proper and improper fractions
- **Proper:** degree of the top < degree of the bottom. **Improper:** degree of the top ≥ degree of the bottom — divide first so that \( \dfrac PQ = \text{quotient} + \dfrac{R}{Q} \).
- **Example:** \( \dfrac{3x^2 + 3x - 2}{(x - 1)(x + 1)} = 3 + \dfrac{3x + 1}{x^2 - 1} \), because \( 3x^2 + 3x - 2 - 3(x^2 - 1) = 3x + 1 \).

## Partial fractions: the three types
- **Distinct linear factors:** \( \dfrac{px + q}{(x - a)(x - b)} = \dfrac{A}{x - a} + \dfrac{B}{x - b} \).
- **Repeated linear factor:** \( \dfrac{\dots}{(x - a)(x - b)^2} = \dfrac{A}{x - a} + \dfrac{B}{x - b} + \dfrac{C}{(x - b)^2} \).
- **Irreducible quadratic factor:** \( \dfrac{\dots}{(x - a)(x^2 + c)} = \dfrac{A}{x - a} + \dfrac{Bx + C}{x^2 + c} \).
- **Method:** write the form, multiply by the whole denominator, then **substitute the roots** (cover-up) and **compare coefficients** for what is left.

## Worked examples
- **Example:** Express \( \dfrac{3x + 2}{x^2 + x - 2} \) in partial fractions.
  - **Formula:** \( \dfrac{3x + 2}{(x + 2)(x - 1)} = \dfrac{A}{x + 2} + \dfrac{B}{x - 1} \)
  - **Solution:** \( 3x + 2 = A(x - 1) + B(x + 2) \); \( x = 1: 5 = 3B \); \( x = -2: -4 = -3A \)
  - **Answer:** \( \dfrac{4}{3(x + 2)} + \dfrac{5}{3(x - 1)} \)
- **Example:** Find Q and R if \( \dfrac{3x^2 + 3x - 2}{(x - 1)(x + 1)} = P + \dfrac{Q}{x - 1} + \dfrac{R}{x + 1} \).
  - **Solution:** \( 3x^2 + 3x - 2 = P(x^2 - 1) + Q(x + 1) + R(x - 1) \); \( x = 1: 4 = 2Q \); \( x = -1: -2 = -2R \); \( x^2 \): \( P = 3 \)
  - **Answer:** \( Q = 2 \), \( R = 1 \)
- **Example (repeated factor):** \( \dfrac{8x^2 + 8x + 9}{(x - 1)(2x + 3)^2} = \dfrac{A}{x - 1} + \dfrac{B}{2x + 3} + \dfrac{C}{(2x + 3)^2} \).
  - **Solution:** \( 8x^2 + 8x + 9 = A(2x + 3)^2 + B(x - 1)(2x + 3) + C(x - 1) \); \( x = 1: 25 = 25A \Rightarrow A = 1 \); \( x = -\tfrac32: 18 - 12 + 9 = -\tfrac52 C \Rightarrow C = -6 \); \( x^2 \): \( 8 = 4A + 2B \Rightarrow B = 2 \)
  - **Answer:** \( \dfrac{1}{x - 1} + \dfrac{2}{2x + 3} - \dfrac{6}{(2x + 3)^2} \)
- **Example (quadratic factor):** \( \dfrac{9x}{(2x + 1)(x^2 + 1)} = \dfrac{A}{2x + 1} + \dfrac{Bx + C}{x^2 + 1} \).
  - **Solution:** \( 9x = A(x^2 + 1) + (Bx + C)(2x + 1) \); \( x = -\tfrac12: -\tfrac92 = \tfrac54 A \Rightarrow A = -\tfrac{18}{5} \); \( x^2: 0 = A + 2B \Rightarrow B = \tfrac95 \); constant: \( 0 = A + C \Rightarrow C = \tfrac{18}{5} \)
  - **Answer:** \( -\dfrac{18}{5(2x + 1)} + \dfrac{9x + 18}{5(x^2 + 1)} \)
- **By substitution:** with \( u = x - 2 \), \( \dfrac{x^3 + 5}{(x - 2)^4} = \dfrac{(u + 2)^3 + 5}{u^4} = \dfrac{u^3 + 6u^2 + 12u + 13}{u^4} = \dfrac1u + \dfrac6{u^2} + \dfrac{12}{u^3} + \dfrac{13}{u^4} \), then put \( u = x - 2 \) back.

## Past questions, step by step
- WAEC 2013: Express \( \dfrac{x^2 + x + 4}{(1 - x)(x^2 + 1)} \) in partial fractions.
  - **Form:** a linear factor gets a number on top; a quadratic factor gets \( Bx + C \): \( \dfrac{A}{1 - x} + \dfrac{Bx + C}{x^2 + 1} \)
  - **Solution:** \( x^2 + x + 4 = A(x^2 + 1) + (Bx + C)(1 - x) \); put x = 1: \( 6 = 2A \Rightarrow A = 3 \); compare \( x^2 \): \( 1 = A - B \Rightarrow B = 2 \); compare constants: \( 4 = A + C \Rightarrow C = 1 \)
  - **Answer:** \( \dfrac{3}{1 - x} + \dfrac{2x + 1}{x^2 + 1} \)

## Common traps
- Divide first when the fraction is improper.
- A repeated factor needs **every power** up to the highest.
- A quadratic factor that does not factorise needs \( Bx + C \) on top, not just B.
- Cancel factors, never terms: \( \dfrac{x + 3}{x + 5} \) does not simplify.

## Quick revision
- Undefined where the bottom is 0; zero where the top is 0.
- Three forms: distinct, repeated, quadratic.
- Cover-up with the roots, then compare coefficients.
- Check by putting a simple value (like x = 0) into both sides.

=== Easy ways to remember ===
## In one minute
- **Improper? Divide first.**
- **Repeated factor: one term for each power.**
- **Roots first, coefficients last.**

=== Step: Rational functions ===
## Where they break 🧠 "Bottom zero: undefined; top zero: a zero"
- \( \dfrac{2x - 3}{(x^2 - 1)(x + 2)} \) is undefined at 1, −1, −2 and zero at \( \tfrac32 \).
- Factorise before cancelling.
- Combine fractions with the LCM of the denominators.
- If the top's degree is not smaller, divide first.

=== Step: Distinct linear factors ===
## Cover-up method 🧠 "Put each root in"
- \( \dfrac{3x + 2}{(x + 2)(x - 1)} = \dfrac{4}{3(x + 2)} + \dfrac{5}{3(x - 1)} \).
- Multiply through by the denominator, then substitute each root.
- One substitution gives one constant directly.
- For an improper fraction the constant term P comes from dividing.

=== Step: Repeated and quadratic factors ===
## Harder forms 🧠 "Every power; Bx + C over a quadratic"
- \( \dfrac{A}{x - 1} + \dfrac{B}{2x + 3} + \dfrac{C}{(2x + 3)^2} \): roots give A and C, the \( x^2 \) coefficient gives B.
- \( \dfrac{A}{2x + 1} + \dfrac{Bx + C}{x^2 + 1} \): one root, then compare \( x^2 \) and constants.
- A substitution like \( u = x - 2 \) splits \( \dfrac{x^3 + 5}{(x - 2)^4} \) quickly.
- Check with x = 0.

## Quick summary
- Domains and zeros of rational functions.
- Proper and improper fractions.
- Partial fractions with distinct, repeated and quadratic factors.

## Quick revision: memory hooks
- 🧠 **"Linear gets a number, quadratic gets a line":** \( \tfrac{A}{x - a} \); \( \tfrac{Bx + C}{x^2 + k} \).
- 🧠 **"Repeated factor? Climb the powers":** \( \tfrac{A}{x - 2} + \tfrac{B}{(x - 2)^2} \).
- 🧠 **Cover-up: "kill a bracket with its root"** — put x = 1 to find the constant over (1 − x).
- 🧠 **Top as big as the bottom? Divide first** (improper fraction).
- 🧠 **Check any option by putting x = 0** into both the question and the option.
"""

N['Indices and Logarithmic Functions'] = r"""
## Laws of indices
- \( a^m \times a^n = a^{m + n} \); \( a^m \div a^n = a^{m - n} \); \( (a^m)^n = a^{mn} \); \( a^0 = 1 \); \( a^{-n} = \dfrac{1}{a^n} \); \( a^{\frac mn} = \left(\sqrt[n]{a}\right)^m \).
- **Example:** Simplify \( \dfrac{625^{\left(\frac{3x}{4} - 1\right)} + 125^{(x - 1)}}{5^{(3x - 2)}} \).
  - **Solution:** \( 625^{\frac{3x}{4} - 1} = 5^{3x - 4} \) and \( 125^{x - 1} = 5^{3x - 3} \); dividing each by \( 5^{3x - 2} \) gives \( 5^{-2} + 5^{-1} \)
  - **Answer:** \( \dfrac{1}{25} + \dfrac15 = \dfrac{6}{25} \)

## Exponential equations
- **Same base:** write both sides with the same base and equate powers: \( 2^{2x - 3y} = 32 = 2^5 \Rightarrow 2x - 3y = 5 \).
- **Quadratic in disguise:** put \( u = 2^y \) (so \( 2^{2y} = u^2 \)).
- **Example:** Solve \( 2^{(2y + 1)} - 5(2^y) + 2 = 0 \).
  - **Solution:** \( 2u^2 - 5u + 2 = 0 \Rightarrow (2u - 1)(u - 2) = 0 \Rightarrow u = \tfrac12 \) or \( 2 \)
  - **Answer:** \( y = -1 \) or \( y = 1 \)
- **Example:** Solve \( 2^{(2y + 2)} - 9(2^y) = -2 \): \( 4u^2 - 9u + 2 = 0 \Rightarrow u = 2 \) or \( \tfrac14 \), so \( y = 1 \) or \( -2 \).
- **Simultaneous:** \( 3(2^x) + 3^{y - 2} = 25 \) and \( 2^x - 3^{y + 1} = -19 \): put \( a = 2^x \), \( b = 3^y \): \( 3a + \tfrac b9 = 25 \) and \( a - 3b = -19 \), giving \( b = 9 \), \( a = 8 \), so \( x = 3 \), \( y = 2 \).

## Logarithms
- \( \log_a b = c \iff a^c = b \). \( \log_a 1 = 0 \), \( \log_a a = 1 \), \( \log_a a^n = n \).
- **Laws:** \( \log xy = \log x + \log y \); \( \log \dfrac xy = \log x - \log y \); \( \log x^n = n \log x \).
- **Change of base:** \( \log_a b = \dfrac{\log_c b}{\log_c a} \); in particular \( \log_a b = \dfrac{1}{\log_b a} \).
- **Example:** Simplify \( \dfrac{\log_2 8 + \log_2 16 - 4\log_2 2}{\log_4 16} \).
  - **Solution:** \( \dfrac{3 + 4 - 4}{2} \)
  - **Answer:** \( \dfrac32 \)
- **Example:** Without tables, evaluate \( \dfrac{\tfrac32 \log 27 - 3\log 5\sqrt5}{\log 0.6} \).
  - **Solution:** \( \tfrac32\log 27 = \tfrac32 \cdot 3\log 3 = \tfrac92\log 3 \) and \( 3\log 5\sqrt5 = 3 \cdot \tfrac32 \log 5 = \tfrac92 \log 5 \), so the top is \( \tfrac92(\log 3 - \log 5) = \tfrac92 \log 0.6 \)
  - **Answer:** \( \tfrac92 \)
- **Expressing in letters:** if \( \log p = a, \log q = b, \log s = c \), then \( \log \dfrac{p^{1/3} q^4}{s^2} = \tfrac13 a + 4b - 2c \).

## Logarithmic equations
- Combine into a single log, then turn into index form; or substitute \( u = \log x \). **Check** that every log is of a positive number.
- **Example:** Solve \( (\log_2 m)^2 - \log_2 m^3 = 10 \).
  - **Solution:** \( u^2 - 3u - 10 = 0 \Rightarrow (u - 5)(u + 2) = 0 \)
  - **Answer:** \( \log_2 m = 5 \) or \( -2 \), so \( m = 32 \) or \( \tfrac14 \)
- **Example:** Solve \( \log_3 x - 3\log_x 3 + 2 = 0 \).
  - **Solution:** \( u = \log_3 x \), \( \log_x 3 = \tfrac1u \): \( u - \tfrac3u + 2 = 0 \Rightarrow u^2 + 2u - 3 = 0 \Rightarrow u = 1 \) or \( -3 \)
  - **Answer:** \( x = 3 \) or \( x = \tfrac{1}{27} \)
- **Making a subject:** \( V = A\log_{10}(M + N) \Rightarrow M + N = 10^{V/A} \Rightarrow N = 10^{V/A} - M \).

## Reduction to linear form and graphs
- \( y = ax^n \): \( \log y = \log a + n\log x \) — plot \( \log y \) against \( \log x \): gradient n, intercept \( \log a \).
- \( y = ab^x \): \( \log y = \log a + x\log b \) — plot \( \log y \) against x.
- The graph of \( y = \log_a x \) (a > 1) passes through (1, 0), rises slowly, and exists only for \( x > 0 \); it is the reflection of \( y = a^x \) in \( y = x \).

## Past questions, step by step
- WAEC 2021: Simplify \( \tfrac13\log 8 + \tfrac13\log 64 - 2\log 6 \).
  - **Formula:** \( n\log a = \log a^n \); \( \log a + \log b = \log ab \); \( \log a - \log b = \log\tfrac{a}{b} \)
  - **Solution:** \( \tfrac13\log 8 = \log 2 \); \( \tfrac13\log 64 = \log 4 \); \( 2\log 6 = \log 36 \); \( \log\dfrac{2 \times 4}{36} = \log\dfrac{8}{36} = \log\dfrac29 \)
  - **Answer:** \( \log\tfrac29 \)
- WAEC 2024: Solve \( 2^{2x} - 5(2^x) + 4 = 0 \).
  - **Method:** let \( p = 2^x \), so \( 2^{2x} = p^2 \).
  - **Solution:** \( p^2 - 5p + 4 = 0 \); \( (p - 1)(p - 4) = 0 \); \( 2^x = 1 \Rightarrow x = 0 \); \( 2^x = 4 \Rightarrow x = 2 \)
  - **Answer:** x = 0 and 2
- WAEC 2025: Evaluate \( \log_{0.25} 8 \).
  - **Solution:** \( 0.25 = 2^{-2} \) and \( 8 = 2^3 \); \( (2^{-2})^k = 2^3 \Rightarrow -2k = 3 \); \( k = -\tfrac32 \)
  - **Answer:** \( -\tfrac32 \)
- WAEC 2020: If \( V = p\log_x(M + N) \), express N in terms of x, p, M and V.
  - **Solution:** \( \log_x(M + N) = \tfrac{V}{p} \); change to index form: \( M + N = x^{V/p} \); \( N = x^{V/p} - M \)
  - **Answer:** \( N = x^{V/p} - M \)

## Common traps
- \( \log(x + y) \ne \log x + \log y \).
- \( (\log x)^2 \ne 2\log x \), but \( \log x^2 = 2\log x \).
- \( 2^{2y + 1} = 2 \cdot (2^y)^2 \), not \( (2^y)^2 + 2 \).
- Reject values that make a log argument zero or negative.

## Quick revision
- Index laws; same base → equate powers.
- \( u = a^x \) turns exponential equations into quadratics.
- Log laws, change of base, \( \log_a b \cdot \log_b a = 1 \).
- Linear form: take logs of both sides.

=== Easy ways to remember ===
## In one minute
- **Same base, equate powers.**
- **Let u = 2ˣ and solve the quadratic.**
- **Log of a product is a sum; of a power, a multiple.**

=== Step: Indices ===
## Index laws 🧠 "Multiply: add powers; power of a power: multiply"
- \( a^{-n} = \tfrac{1}{a^n} \), \( a^{\frac mn} = (\sqrt[n]{a})^m \), \( a^0 = 1 \).
- Write 625, 125, 25 as powers of 5 before simplifying.
- Divide each term by the common power: \( 5^{-2} + 5^{-1} = \tfrac{6}{25} \).
- Same base on both sides: equate the indices.

=== Step: Exponential equations ===
## Hidden quadratics 🧠 "Let u = 2ʸ"
- \( 2^{2y + 1} - 5(2^y) + 2 = 0 \Rightarrow 2u^2 - 5u + 2 = 0 \).
- \( u = \tfrac12 \) or 2, so y = −1 or 1.
- \( 2^{2y + 2} = 4u^2 \), \( 2^{y - 2} = \tfrac u4 \).
- A negative u is impossible, since \( 2^y > 0 \).

=== Step: Logarithms ===
## Log laws 🧠 "Product → sum, quotient → difference, power → multiple"
- \( \log_2 8 + \log_2 16 - 4\log_2 2 = 3 \), divided by \( \log_4 16 = 2 \) gives \( \tfrac32 \).
- \( \log_x 3 = \tfrac{1}{\log_3 x} \).
- Quadratic in \( \log x \): \( (\log_2 m)^2 - 3\log_2 m - 10 = 0 \Rightarrow m = 32 \) or \( \tfrac14 \).
- \( y = ax^n \) becomes a straight line of \( \log y \) against \( \log x \).

## Quick summary
- Laws of indices and exponential equations.
- Laws of logarithms and change of base.
- Log equations and reduction to linear form.

## Quick revision: memory hooks
- 🧠 **"A log is a power":** \( \log_a b = c \iff a^c = b \) — "base to the answer gives the number".
- 🧠 **"Product adds, quotient subtracts, power comes to the front."**
- 🧠 **"Same base, compare powers":** write both sides as powers of 2, 3 or 10.
- 🧠 **Hidden quadratic: \( a^{2x} = (a^x)^2 \)** — substitute \( p = a^x \).
- 🧠 **Change of base:** \( \log_a b = \dfrac{\log b}{\log a} \); \( \log_a a = 1 \), \( \log 1 = 0 \).
"""

N['Permutation and Combinations'] = r"""
## Factorials and the counting principle
- \( n! = n(n - 1)(n - 2)\cdots 2 \cdot 1 \), with \( 0! = 1 \).
- **Multiplication principle:** if one job can be done in m ways and a second in n ways, both can be done in \( mn \) ways.
- **Example:** A man has 6 airlines (Nigeria → Ghana) and 4 shipping lines (Ghana → Liberia), returning the same way by a **different** airline and shipping line: \( 6 \times 4 \times 3 \times 5 = 360 \) ways.

## Permutations (order matters)
- Arrangements of r objects from n: \( {}^nP_r = \dfrac{n!}{(n - r)!} \). All n objects in a row: \( n! \).
- **Identical objects:** arrangements of n objects with p alike and q alike: \( \dfrac{n!}{p!\,q!} \). "STATISTICS": \( \dfrac{10!}{3!\,3!\,2!} \).
- **In a circle:** \( (n - 1)! \).
- **Together:** treat the group as one block, then arrange inside the block. **Not together** = total − together.
- **Example:** A family of 6 sits in a row. In how many ways if the father and mother are not together?
  - **Solution:** total \( 6! = 720 \); together: \( 5! \times 2! = 240 \)
  - **Answer:** \( 720 - 240 = 480 \)
- **Example:** 2 Maths, 5 different Physics and 3 different Chemistry books; books of each subject stand together.
  - **Solution:** arrange 3 blocks: \( 3! \); inside: \( 2! \times 5! \times 3! \) (if the Maths books are different)
  - **Answer:** \( 6 \times 2 \times 120 \times 6 = 8640 \)
- **Numbers:** four-digit odd numbers greater than 4000 from 1, 7, 3, 8, 2 with repetition: first digit 7 or 8 (2 ways), last digit 1, 7 or 3 (3 ways), the middle two 5 × 5: \( 2 \times 5 \times 5 \times 3 = 150 \).
- **Equation:** \( {}^kP_2 = 72 \Rightarrow k(k - 1) = 72 \Rightarrow k = 9 \).

## Combinations (order does not matter)
- Selections of r from n: \( {}^nC_r = \binom nr = \dfrac{n!}{r!(n - r)!} \). Also \( {}^nC_r = {}^nC_{n - r} \) and \( {}^nP_r = r! \, {}^nC_r \).
- **Example:** A committee of 2 tutors and 5 pupils from 6 tutors and 10 pupils, with one particular tutor always on it and two particular pupils always on it.
  - **Solution:** tutors: the particular one is in, choose 1 of the other 5: \( {}^5C_1 \); pupils: 2 are in, choose 3 of the other 8: \( {}^8C_3 \)
  - **Answer:** \( 5 \times 56 = 280 \)
- **"At least one":** total − none. **Triangles from 6 points (no three collinear):** \( {}^6C_3 = 20 \).
- **Example:** Solve \( {}^{5y}C_2 = 190 \).
  - **Solution:** \( \dfrac{5y(5y - 1)}{2} = 190 \Rightarrow 5y(5y - 1) = 380 = 20 \times 19 \)
  - **Answer:** \( 5y = 20 \), so \( y = 4 \)

## Algebra with nCr
- \( {}^nC_1 = n \), \( {}^nC_2 = \dfrac{n(n - 1)}{2} \), \( {}^nC_3 = \dfrac{n(n - 1)(n - 2)}{6} \).
- **Example:** Simplify \( {}^{n + 1}C_3 - {}^{n - 1}C_3 \).
  - **Solution:** \( \dfrac{(n + 1)n(n - 1) - (n - 1)(n - 2)(n - 3)}{6} = \dfrac{(n - 1)[n^2 + n - (n^2 - 5n + 6)]}{6} = \dfrac{(n - 1)(6n - 6)}{6} \)
  - **Answer:** \( (n - 1)^2 \)
- **Pascal's rule:** \( {}^nC_r + {}^nC_{r - 1} = {}^{n + 1}C_r \).
- **Example:** \( {}^nC_4, {}^nC_5, {}^nC_6 \) in A.P.: \( 2\,{}^nC_5 = {}^nC_4 + {}^nC_6 \) simplifies to \( n^2 - 21n + 98 = 0 \), so \( n = 7 \) or 14.

## Probability with selections
- \( P = \dfrac{\text{favourable selections}}{\text{total selections}} \). From 8 boys and 6 girls choose 2: P(same sex) \( = \dfrac{{}^8C_2 + {}^6C_2}{{}^{14}C_2} = \dfrac{28 + 15}{91} = \dfrac{43}{91} \).

## Past questions, step by step
- WAEC 2023: How many committees of 3 women and 2 men can be chosen from 7 men and 5 women?
  - **Formula:** \( ^nC_r = \dfrac{n!}{r!(n - r)!} \); "and" → multiply
  - **Solution:** women: \( ^5C_3 = 10 \); men: \( ^7C_2 = 21 \); \( 10 \times 21 = 210 \)
  - **Answer:** 210
- WAEC 2008: A test has 12 questions; candidates answer 10, and the first 6 are compulsory. How many ways can a candidate choose?
  - **Solution:** 6 are already fixed; choose the other 4 from the remaining 6; \( ^6C_4 = 15 \)
  - **Answer:** 15
- WAEC 2018: In how many ways can the letters of ELECTIVE be arranged?
  - **Solution:** 8 letters; E appears 3 times; \( \dfrac{8!}{3!} = \dfrac{40320}{6} = 6720 \)
  - **Answer:** 6720
- WAEC 2019: If \( ^nC_2 = 15 \), find n.
  - **Solution:** \( \dfrac{n(n - 1)}{2} = 15 \); \( n(n - 1) = 30 = 6 \times 5 \); n = 6
  - **Answer:** 6

## Common traps
- Arrangement (order matters) → P; selection (committee, team, hand) → C.
- "Not together" = total − together.
- A particular person **in** the committee: remove them from both n and r.
- \( 0! = 1 \) and \( {}^nC_0 = 1 \).

## Quick revision
- \( {}^nP_r = \dfrac{n!}{(n - r)!} \); \( {}^nC_r = \dfrac{n!}{r!(n - r)!} \).
- Identical items: divide by the factorial of each repeat.
- Blocks for "together"; complement for "not together" and "at least one".
- Circle: \( (n - 1)! \).

=== Easy ways to remember ===
## In one minute
- **Order matters → P. Choosing a group → C.**
- **Together: glue them into one block.**
- **At least one = total − none.**

=== Step: Counting and permutations ===
## Arranging 🧠 "Fill the boxes from the most restricted"
- Fill the restricted positions first (first digit, last digit), then the rest.
- \( {}^nP_r = n(n - 1)\cdots \) (r factors): \( {}^9P_3 = 504 \).
- Repeated letters: divide by \( p!\,q! \).
- Not together = all − together.

=== Step: Combinations ===
## Choosing 🧠 "A committee has no order"
- \( {}^nC_r = \tfrac{{}^nP_r}{r!} \): \( {}^{15}C_3 = 455 \).
- Particular people in: take them out of both n and r.
- Several groups: multiply the choices for each group.
- At least one woman = all committees − all-men committees.

=== Step: nCr algebra ===
## Equations with nCr 🧠 "Write it as a product, then solve"
- \( {}^nC_2 = \tfrac{n(n - 1)}{2} \): \( {}^{5y}C_2 = 190 \Rightarrow 5y = 20 \).
- \( {}^{n + 1}C_3 - {}^{n - 1}C_3 = (n - 1)^2 \).
- \( {}^nC_r = {}^nC_{n - r} \).
- Terms in A.P.: middle × 2 = sum of the outer two.

## Quick summary
- Factorials and the counting principle.
- Permutations, including identical items and restrictions.
- Combinations and their use in probability.

## Quick revision: memory hooks
- 🧠 **"Permutation = Position; Combination = Committee."**
- 🧠 **"AND multiplies, OR adds."**
- 🧠 **"Compulsory items are already chosen"** — only choose the rest from the rest.
- 🧠 **Repeated letters: divide by each repeat's factorial.**
- 🧠 **\( ^nC_2 = \tfrac{n(n - 1)}{2} \)** — the handshake count.
"""

N['Binomial Theorem'] = r"""
## The binomial expansion
- For a positive whole number n:
\[ (a + b)^n = a^n + {}^nC_1 a^{n - 1}b + {}^nC_2 a^{n - 2}b^2 + \dots + b^n. \]
- The **general term** (the \( (r + 1) \)th) is \( T_{r + 1} = {}^nC_r\, a^{n - r} b^r \).
- **Pascal's triangle** gives the coefficients: n = 4: 1, 4, 6, 4, 1; n = 5: 1, 5, 10, 10, 5, 1; n = 6: 1, 6, 15, 20, 15, 6, 1; n = 7: 1, 7, 21, 35, 35, 21, 7, 1.
- There are \( n + 1 \) terms, and the powers in each term add up to n.

## Expanding
- **Example:** Expand \( (2 - x)^5 \) in ascending powers of x.
  - **Formula:** \( \sum {}^5C_r\, 2^{5 - r}(-x)^r \)
  - **Solution:** \( 32 + 5(16)(-x) + 10(8)x^2 + 10(4)(-x^3) + 5(2)x^4 - x^5 \)
  - **Answer:** \( 32 - 80x + 80x^2 - 40x^3 + 10x^4 - x^5 \)
- **Using it to evaluate:** \( (1.98)^5 = (2 - 0.02)^5 \): put \( x = 0.02 \): \( 32 - 1.6 + 0.032 - 0.00032 + \dots \approx 30.4317 \).
- **Example:** \( (1 + x)^4 = 1 + 4x + 6x^2 + 4x^3 + x^4 \); \( \left(\tfrac54\right)^4 = (1 + 0.25)^4 = 1 + 1 + 0.375 + 0.0625 + 0.00390625 = 2.441 \) (3 d.p.).

## Finding a particular term or coefficient
- Write the general term, collect the powers of x, and set the power you want.
- **Example:** Find the term independent of x in \( \left(x^2 - \dfrac1x\right)^6 \).
  - **Solution:** \( T_{r + 1} = {}^6C_r (x^2)^{6 - r}(-x^{-1})^r = {}^6C_r (-1)^r x^{12 - 3r} \); \( 12 - 3r = 0 \Rightarrow r = 4 \)
  - **Answer:** \( {}^6C_4 = 15 \)
- **Example:** The coefficients of \( x^2 \) and \( x^3 \) in \( (p + qx)^7 \) are equal. Express q in terms of p.
  - **Solution:** \( {}^7C_2 p^5 q^2 = {}^7C_3 p^4 q^3 \Rightarrow 21p = 35q \)
  - **Answer:** \( q = \tfrac35 p \)
- **Example:** In \( (1 + ax)^n \), the coefficients of x and \( x^2 \) are 2 and \( \tfrac32 \). Find a and n.
  - **Solution:** \( na = 2 \) and \( \dfrac{n(n - 1)}{2}a^2 = \dfrac32 \Rightarrow n(n - 1)a^2 = 3 \); divide by \( n^2a^2 = 4 \): \( \dfrac{n - 1}{n} = \dfrac34 \)
  - **Answer:** \( n = 4 \), \( a = \tfrac12 \)
- **Coefficients in A.P.:** for \( (1 + x)^7 \) the 5th, 6th and 7th coefficients are 35, 21, 7: common difference −14.

## Approximation
- For small x, \( (1 + x)^n \approx 1 + nx \) (and \( + \tfrac{n(n - 1)}{2}x^2 \) for more accuracy).
- **Example:** A rectangle has one side three times the other. If the perimeter increases by 2%, both sides increase by 2%, so the area becomes \( (1.02)^2 \approx 1 + 2(0.02) = 1.04 \) times as large — an increase of about **4%** (exactly 4.04%).
- **Example:** \( (0.998)^{10} = (1 - 0.002)^{10} \approx 1 - 0.02 = 0.98 \).

## Properties of the coefficients
- The coefficients are **symmetric**: \( {}^nC_r = {}^nC_{n - r} \), so the 2nd and the 2nd-from-last coefficients are equal.
- The **sum** of the coefficients of \( (1 + x)^n \) is \( 2^n \) (put x = 1); for any \( (a + bx)^n \) it is \( (a + b)^n \).
- **Middle term:** when n is even there is one middle term, \( T_{\frac n2 + 1} \); when n is odd there are two, \( T_{\frac{n + 1}{2}} \) and \( T_{\frac{n + 3}{2}} \).
- **Example:** Find the middle term of \( (1 + 3x)^6 \).
  - **Formula:** \( T_{r + 1} = {}^6C_r (3x)^r \), middle term \( T_4 \) (r = 3)
  - **Solution:** \( {}^6C_3 \times 27x^3 = 20 \times 27x^3 \)
  - **Answer:** \( 540x^3 \)
- **Using an expansion to evaluate:** \( (1 + 3x)^6 \) with \( x = 0.01 \) gives \( (1.03)^6 \approx 1 + 0.18 + 0.0135 + 0.00054 = 1.194 \) (4 s.f.).

## Binomial theorem and probability
- The terms of \( (q + p)^n \) give binomial probabilities: \( P(X = r) = {}^nC_r\, p^r q^{n - r} \) (see Probability).

## Past questions, step by step
- WAEC 2012: Find the constant term in \( \left(2x - \dfrac3x\right)^8 \).
  - **Formula:** general term \( T_{r+1} = {^nC_r}\,a^{n-r}b^r \)
  - **Solution:** \( {^8C_r}(2x)^{8-r}\left(-\tfrac3x\right)^r \); power of x: \( (8 - r) - r = 0 \Rightarrow r = 4 \); \( {^8C_4} \times 2^4 \times (-3)^4 \); \( = 70 \times 16 \times 81 = 90720 \)
  - **Answer:** 90720
- WAEC 2022: Find the coefficient of \( x^3y^2 \) in \( (x - 2y)^5 \).
  - **Solution:** \( y^2 \) means r = 2; \( {^5C_2}\,x^3(-2y)^2 \); \( = 10 \times 4\,x^3y^2 \)
  - **Answer:** 40
- WAEC 2021: \( (1 - 2x)^4 = 1 + px + qx^2 - 32x^3 + 16x^4 \). Find q − p.
  - **Solution:** \( p = 4 \times (-2) = -8 \); \( q = 6 \times (-2)^2 = 24 \); \( q - p = 24 + 8 = 32 \)
  - **Answer:** 32
- WAEC 2016: Find the coefficient of \( x^3 \) in \( \left[\tfrac13(2 + x)\right]^6 \).
  - **Solution:** \( \tfrac{1}{3^6}(2 + x)^6 \); the \( x^3 \) term of \( (2 + x)^6 \) is \( {^6C_3} \times 2^3 = 20 \times 8 = 160 \); \( \tfrac{160}{729} \)
  - **Answer:** \( \tfrac{160}{729} \)

## Common traps
- Keep the sign with b: in \( (2 - x)^5 \) the odd powers of x are negative.
- \( (2x)^3 = 8x^3 \), not \( 2x^3 \).
- The rth term is \( T_r \) with \( {}^nC_{r - 1} \), so the 5th term uses \( {}^nC_4 \).
- Approximations need x small (|x| much less than 1).

## Quick revision
- \( T_{r + 1} = {}^nC_r a^{n - r} b^r \).
- Pascal's triangle for small n.
- Collect powers to find a required term.
- \( (1 + x)^n \approx 1 + nx \) for small x.

=== Easy ways to remember ===
## In one minute
- **General term: nCr, a down, b up.**
- **The rth term uses r − 1.**
- **Small x: (1 + x)ⁿ ≈ 1 + nx.**

=== Step: Expanding ===
## Writing out the terms 🧠 "Powers of a fall, powers of b rise"
- Coefficients from Pascal's triangle: 1, 5, 10, 10, 5, 1 for n = 5.
- \( (2 - x)^5 = 32 - 80x + 80x^2 - 40x^3 + 10x^4 - x^5 \).
- Put x = 0.02 to get \( (1.98)^5 \approx 30.4317 \).
- Keep the minus sign inside every odd power.

=== Step: A particular term ===
## Picking one term 🧠 "Write the power of x and set it"
- \( T_{r + 1} = {}^nC_r a^{n - r} b^r \).
- Constant term: set the power of x to 0.
- Equal coefficients: set two general terms equal and cancel.
- Two coefficients give two equations: divide one by the other.

=== Step: Approximation ===
## Quick estimates 🧠 "One plus n x"
- \( (1.02)^2 \approx 1.04 \): a 2% rise in length gives about a 4% rise in area.
- \( (1 - 0.002)^{10} \approx 0.98 \).
- Add \( \tfrac{n(n - 1)}{2}x^2 \) for more accuracy.
- The binomial terms also give binomial probabilities.

## Quick summary
- The binomial expansion and the general term.
- Finding particular terms and coefficients.
- Approximations with small x.

## Quick revision: memory hooks
- 🧠 **Pascal's triangle "add the two above":** 1, 4, 6, 4, 1 for n = 4; 1, 5, 10, 10, 5, 1 for n = 5.
- 🧠 **"Powers see-saw":** the first term's power falls as the second's rises; they always add to n.
- 🧠 **General term "nCr, first to (n − r), second to r".**
- 🧠 **Constant term: "make the x-powers cancel"** — solve for r.
- 🧠 **"Carry the sign inside":** in \( (a - b)^n \), use \( (-b)^r \) — odd r gives a negative.
"""

N['Sequences and Series'] = r"""
## Sequences and series
- A **sequence** is an ordered list of terms \( T_1, T_2, T_3, \dots \); a **series** is their sum. A sequence can be **finite** or **infinite**, and may be given by a formula for \( T_n \) or by a recurrence rule.
- **Example:** \( T_n = 3n - 1 \) gives 2, 5, 8, 11, …

## Arithmetic progression (linear sequence)
- Common difference d: \( T_n = a + (n - 1)d \); \( S_n = \dfrac n2[2a + (n - 1)d] = \dfrac n2(a + l) \).
- Three terms in A.P.: \( a - d, a, a + d \); the middle term is the average of its neighbours.
- **Example:** The 21st term of an A.P. is \( 5\tfrac12 \) and the sum of the first 21 terms is \( 94\tfrac12 \). Find a, d and \( S_{30} \).
  - **Solution:** \( S_{21} = \tfrac{21}{2}(a + 5.5) = 94.5 \Rightarrow a = 3.5 \); \( 3.5 + 20d = 5.5 \Rightarrow d = 0.1 \); \( S_{30} = 15[7 + 29(0.1)] \)
  - **Answer:** \( a = 3\tfrac12 \), \( d = \tfrac1{10} \), \( S_{30} = 148.5 \)
- **Example:** How many terms of \( -3 - 1 + 1 + \dots \) add up to 165?
  - **Solution:** \( \tfrac n2[-6 + 2(n - 1)] = 165 \Rightarrow n^2 - 4n - 165 = 0 \Rightarrow (n - 15)(n + 11) = 0 \)
  - **Answer:** 15 terms
- **Example:** Sum of the natural numbers between 403 and 603 divisible by 7: first 406, last 602, \( n = \tfrac{602 - 406}{7} + 1 = 29 \), \( S = \tfrac{29}{2}(406 + 602) = 14\,616 \).
- **Applications:** savings that increase by a fixed amount each week (N180, N260, N340, … gives a = 180, d = 80); a jogger adding 250 m daily.

## Geometric progression (exponential sequence)
- Common ratio r: \( T_n = ar^{n - 1} \); \( S_n = \dfrac{a(r^n - 1)}{r - 1} = \dfrac{a(1 - r^n)}{1 - r} \).
- **Sum to infinity** (only when \( |r| < 1 \)): \( S_\infty = \dfrac{a}{1 - r} \).
- Three terms in G.P.: \( \tfrac ar, a, ar \); the middle term squared equals the product of its neighbours.
- **Example:** The sum of three terms of a decreasing G.P. is 7 and their product is 8. Find them.
  - **Solution:** \( \tfrac ar \cdot a \cdot ar = a^3 = 8 \Rightarrow a = 2 \); \( \tfrac2r + 2 + 2r = 7 \Rightarrow 2r^2 - 5r + 2 = 0 \Rightarrow r = \tfrac12 \) (decreasing)
  - **Answer:** 4, 2, 1
- **Example (compound growth):** \( A(1 + r) + A(1 + r)^2 + \dots + A(1 + r)^n = \dfrac{A(1 + r)[(1 + r)^n - 1]}{r} \).
- **Recurring decimals:** \( 0.\dot{3} = \dfrac{0.3}{1 - 0.1} = \dfrac13 \).

## When A.P. and G.P. are linked
- **Example:** The 1st, 3rd and 7th terms of an A.P. are consecutive terms of a G.P. Then \( (a + 2d)^2 = a(a + 6d) \Rightarrow 4d^2 = 2ad \Rightarrow a = 2d \) (d ≠ 0), and the common ratio is \( \dfrac{a + 2d}{a} = 2 \).
- **Example:** The 1st, 2nd and 5th terms of an A.P. form a G.P.: \( (a + d)^2 = a(a + 4d) \Rightarrow d = 2a \), so the ratio is 3.

## Recurrence series
- A rule like \( T_n = 4T_{n - 1} - 3 \) gives each term from the one before.
- **Example:** If \( 2T_3 = 5T_2 \) and \( T_n = 4T_{n - 1} - 3 \), find the first three terms.
  - **Solution:** \( T_2 = 4T_1 - 3 \), \( T_3 = 16T_1 - 15 \); \( 2(16T_1 - 15) = 5(4T_1 - 3) \Rightarrow 12T_1 = 15 \)
  - **Answer:** \( T_1 = \tfrac54 \), \( T_2 = 2 \), \( T_3 = 5 \)
- **Sigma notation:** \( \sum_{r = 1}^{n} r = \tfrac{n(n + 1)}{2} \), \( \sum r^2 = \tfrac{n(n + 1)(2n + 1)}{6} \).

## Past questions, step by step
- WAEC 2024: Find the sum of the first 20 terms of −7, −3, 1, …
  - **Formula:** \( S_n = \tfrac{n}{2}[2a + (n - 1)d] \)
  - **Solution:** a = −7, d = 4; \( S_{20} = 10[-14 + 19 \times 4] \); \( = 10 \times 62 = 620 \)
  - **Answer:** 620
- WAEC 2013: The 4th term of a G.P. is 192 and the 9th is 6. Find the common ratio.
  - **Solution:** \( \dfrac{T_9}{T_4} = r^5 \); \( r^5 = \dfrac{6}{192} = \dfrac{1}{32} \); \( r = \tfrac12 \)
  - **Answer:** \( \tfrac12 \)
- WAEC 2014: 2, k + 1, 8 form a G.P. Find k.
  - **Fact:** the middle term of three G.P. terms squared = product of the outer two.
  - **Solution:** \( (k + 1)^2 = 16 \); \( k + 1 = \pm 4 \); k = 3 or k = −5
  - **Answer:** 3 and −5
- WAEC 2016: −6, \( -2\tfrac12 \), …, 71 is a linear sequence. How many terms?
  - **Solution:** d = 3.5; \( 71 = -6 + (n - 1)(3.5) \); \( 77 = 3.5(n - 1) \); \( n - 1 = 22 \Rightarrow n = 23 \)
  - **Answer:** 23

## Common traps
- \( T_n \) uses \( n - 1 \), not n.
- \( S_\infty \) exists only for \( |r| < 1 \).
- "Between 403 and 603" excludes the end values if they are not multiples.
- In a G.P. word problem, check whether the first payment is \( A \) or \( A(1 + r) \).

## Quick revision
- A.P.: \( T_n = a + (n - 1)d \), \( S_n = \tfrac n2[2a + (n - 1)d] \).
- G.P.: \( T_n = ar^{n - 1} \), \( S_n = \tfrac{a(r^n - 1)}{r - 1} \), \( S_\infty = \tfrac{a}{1 - r} \).
- A.P. middle: average; G.P. middle: geometric mean.
- Recurrence: build each term from the previous one.

=== Easy ways to remember ===
## In one minute
- **A.P. adds d; G.P. multiplies by r.**
- **nth term uses n − 1.**
- **Infinite sum only if the ratio is between −1 and 1.**

=== Step: Arithmetic progressions ===
## Adding the same step 🧠 "First plus (n − 1) steps"
- \( T_n = a + (n - 1)d \); \( S_n = \tfrac n2(a + l) \).
- Two facts give two equations in a and d.
- Number of multiples between two numbers: \( \tfrac{\text{last} - \text{first}}{d} + 1 \).
- Sum of n terms = 165 gives a quadratic in n; reject the negative root.

=== Step: Geometric progressions ===
## Multiplying by r 🧠 "First times r to the (n − 1)"
- \( T_n = ar^{n - 1} \); \( S_n = \tfrac{a(r^n - 1)}{r - 1} \).
- Three terms \( \tfrac ar, a, ar \): the product is \( a^3 \).
- \( S_\infty = \tfrac{a}{1 - r} \) for \( |r| < 1 \).
- Compound interest and growth problems are G.P.s with \( r = 1 + \text{rate} \).

=== Step: Linked and recurrence sequences ===
## A.P. meets G.P. 🧠 "Middle squared = product of the ends"
- A.P. terms in G.P.: \( (a + 2d)^2 = a(a + 6d) \) gives \( a = 2d \).
- Recurrence \( T_n = 4T_{n - 1} - 3 \): write each term in terms of \( T_1 \).
- Use the extra condition to find \( T_1 \).
- Sigma sums: \( \sum r = \tfrac{n(n + 1)}{2} \).

## Quick summary
- A.P. and G.P. terms and sums.
- Sum to infinity and applications.
- Linked sequences and recurrence relations.

## Quick revision: memory hooks
- 🧠 **"Linear sequence = A.P. (adds); exponential sequence = G.P. (multiplies)."** WAEC uses both names.
- 🧠 **"n − 1 steps":** \( T_n = a + (n - 1)d \), \( T_n = ar^{n-1} \).
- 🧠 **Two G.P. terms → divide; two A.P. terms → subtract.** The gap in positions is the power or the multiple.
- 🧠 **Middle of three:** A.P. → \( 2b = a + c \); G.P. → \( b^2 = ac \).
- 🧠 **Sum to infinity "only if it shrinks":** \( \tfrac{a}{1 - r} \), with \( |r| < 1 \).
"""

N['Matrices and Linear Transformation'] = r"""
## Matrices and their operations
- A matrix of **order** m × n has m rows and n columns. Equal matrices have the same order and equal corresponding entries.
- **Add/subtract** entry by entry (same order). **Scalar multiple:** multiply every entry.
- **Multiplication** AB is possible when the columns of A equal the rows of B; entry (i, j) = row i of A · column j of B. In general \( AB \ne BA \).
- **Identity** \( I = \begin{pmatrix} 1 & 0 \\ 0 & 1 \end{pmatrix} \): \( AI = IA = A \).
- **Example:** \( B = \begin{pmatrix} 3 & 1 \\ 5 & 2 \end{pmatrix} \). Find \( B^2 \).
  - **Solution:** \( \begin{pmatrix} 9 + 5 & 3 + 2 \\ 15 + 10 & 5 + 4 \end{pmatrix} \)
  - **Answer:** \( \begin{pmatrix} 14 & 5 \\ 25 & 9 \end{pmatrix} \)
- **Equations:** equate corresponding entries to find unknowns such as x and y.

## Determinants
- \( 2 \times 2 \): \( \begin{vmatrix} a & b \\ c & d \end{vmatrix} = ad - bc \).
- \( 3 \times 3 \) (expand along the first row): \( \begin{vmatrix} a & b & c \\ d & e & f \\ g & h & i \end{vmatrix} = a(ei - fh) - b(di - fg) + c(dh - eg) \) — signs \( + - + \).
- **Example:** Evaluate \( \begin{vmatrix} 1 & 2 & -1 \\ 2 & 3 & -1 \\ -1 & 1 & 3 \end{vmatrix} \).
  - **Solution:** \( 1(9 + 1) - 2(6 - 1) + (-1)(2 + 3) = 10 - 10 - 5 \)
  - **Answer:** \( -5 \)
- A matrix is **singular** (no inverse) when its determinant is 0.

## Simultaneous equations by determinants (Cramer's rule)
- For \( a_1x + b_1y + c_1z = d_1 \) etc.: \( x = \dfrac{\Delta_x}{\Delta} \), \( y = \dfrac{\Delta_y}{\Delta} \), \( z = \dfrac{\Delta_z}{\Delta} \), where \( \Delta_x \) replaces the x column by the constants.
- **Example:** Solve \( x + 2y - z = 4 \), \( 2x + 3y - z = 2 \), \( -x + y + 3z = -1 \) (Δ = −5).
  - **Solution:** \( \Delta_x = \begin{vmatrix} 4 & 2 & -1 \\ 2 & 3 & -1 \\ -1 & 1 & 3 \end{vmatrix} = 4(10) - 2(5) - 1(5) = 25 \), so \( x = \tfrac{25}{-5} = -5 \); \( \Delta_y = \begin{vmatrix} 1 & 4 & -1 \\ 2 & 2 & -1 \\ -1 & -1 & 3 \end{vmatrix} = 1(5) - 4(5) - 1(0) = -15 \), so \( y = 3 \); \( \Delta_z = \begin{vmatrix} 1 & 2 & 4 \\ 2 & 3 & 2 \\ -1 & 1 & -1 \end{vmatrix} = 1(-5) - 2(0) + 4(5) = 15 \), so \( z = -3 \)
  - **Answer:** \( x = -5, y = 3, z = -3 \) (check: \( -5 + 6 + 3 = 4 \) ✓)
- Always **check** your answers in one of the original equations: an arithmetic slip in one determinant is the usual error.

## Inverse of a 2 × 2 matrix
- \( A = \begin{pmatrix} a & b \\ c & d \end{pmatrix} \Rightarrow A^{-1} = \dfrac{1}{ad - bc}\begin{pmatrix} d & -b \\ -c & a \end{pmatrix} \): **swap** the leading diagonal, **change the signs** of the other two, divide by the determinant.
- **Solving** \( AX = B \): \( X = A^{-1}B \).
- **Example:** Solve \( -2x + y = 3 \), \( -x + 4y = 1 \) by the matrix method.
  - **Solution:** \( \det = -8 + 1 = -7 \); \( \begin{pmatrix} x \\ y \end{pmatrix} = -\dfrac17 \begin{pmatrix} 4 & -1 \\ 1 & -2 \end{pmatrix}\begin{pmatrix} 3 \\ 1 \end{pmatrix} = -\dfrac17\begin{pmatrix} 11 \\ 1 \end{pmatrix} \)
  - **Answer:** \( x = -\tfrac{11}{7} \), \( y = -\tfrac17 \)

## Linear transformations
- A transformation \( (x, y) \to (ax + by, cx + dy) \) has matrix \( \begin{pmatrix} a & b \\ c & d \end{pmatrix} \): the coefficients of x and y in each new coordinate form a row.
- **Example:** \( A : (x, y) \to (2x - y, -5x + 3y) \) has matrix \( \begin{pmatrix} 2 & -1 \\ -5 & 3 \end{pmatrix} \).
- **Image** of a point: multiply the matrix by its column vector. **"N followed by M"** is the single matrix \( MN \) (the first one acts nearest the point).
- **Finding the matrix from images:** if (2, −3) → (3, 4) and (4, 5) → (5, 6), then \( A\begin{pmatrix} 2 & 4 \\ -3 & 5 \end{pmatrix} = \begin{pmatrix} 3 & 5 \\ 4 & 6 \end{pmatrix} \), so \( A = \begin{pmatrix} 3 & 5 \\ 4 & 6 \end{pmatrix}\begin{pmatrix} 2 & 4 \\ -3 & 5 \end{pmatrix}^{-1} \).
- **Point whose image is given:** \( X = A^{-1}(\text{image}) \).
- **Area:** the area of the image = |det A| × the original area.
- **Standard transformations:** reflection in the x-axis \( \begin{pmatrix} 1 & 0 \\ 0 & -1 \end{pmatrix} \); in \( y = x \) \( \begin{pmatrix} 0 & 1 \\ 1 & 0 \end{pmatrix} \); rotation through θ anticlockwise about O \( \begin{pmatrix} \cos\theta & -\sin\theta \\ \sin\theta & \cos\theta \end{pmatrix} \); enlargement scale k \( \begin{pmatrix} k & 0 \\ 0 & k \end{pmatrix} \).

## Past questions, step by step
- WAEC 2013: \( P = \begin{pmatrix} y - 2 & y - 1 \\ y - 4 & y + 2 \end{pmatrix} \) and |P| = −23. Find y.
  - **Formula:** \( \begin{vmatrix} a & b \\ c & d \end{vmatrix} = ad - bc \)
  - **Solution:** \( (y - 2)(y + 2) - (y - 1)(y - 4) \); \( = (y^2 - 4) - (y^2 - 5y + 4) \); \( = 5y - 8 \); \( 5y - 8 = -23 \Rightarrow 5y = -15 \Rightarrow y = -3 \)
  - **Answer:** y = −3
- WAEC 2025: \( \begin{pmatrix} 2 & -3 \\ 1 & 4 \end{pmatrix}\begin{pmatrix} -6 \\ p \end{pmatrix} = \begin{pmatrix} 3 \\ -26 \end{pmatrix} \). Find p.
  - **Method:** multiply row by column, then compare entries.
  - **Solution:** top row: \( -12 - 3p = 3 \Rightarrow p = -5 \); check the bottom row: \( -6 + 4(-5) = -26 \) ✓
  - **Answer:** p = −5
- WAEC 2022: T: (x, y) → (3x − y, x + 4y). Find the image of (2, −1).
  - **Solution:** \( 3(2) - (-1) = 7 \); \( 2 + 4(-1) = -2 \)
  - **Answer:** (7, −2)
- WAEC 2021: \( M = \begin{pmatrix} 3 & 2 \\ -1 & 4 \end{pmatrix} \), \( N = \begin{pmatrix} 5 & 6 \\ -2 & -3 \end{pmatrix} \). Find 3M − 2N.
  - **Solution:** \( 3M = \begin{pmatrix} 9 & 6 \\ -3 & 12 \end{pmatrix} \); \( 2N = \begin{pmatrix} 10 & 12 \\ -4 & -6 \end{pmatrix} \); subtract entry by entry
  - **Answer:** \( \begin{pmatrix} -1 & -6 \\ 1 & 18 \end{pmatrix} \)

## Common traps
- Matrix multiplication is row × column and not commutative.
- Second entry of a 3 × 3 expansion has a **minus** sign.
- "P followed by Q" is QP, not PQ.
- Divide by the determinant when finding the inverse.
- Check the solution of simultaneous equations by substitution.

## Quick revision
- \( \det \begin{pmatrix} a & b \\ c & d \end{pmatrix} = ad - bc \); 3 × 3 with \( + - + \).
- Inverse: swap, change signs, divide by det.
- Cramer: replace a column with the constants.
- Transformation matrix from the coefficients; images by multiplication.

=== Easy ways to remember ===
## In one minute
- **ad − bc for every 2 × 2.**
- **Inverse: swap, change signs, divide.**
- **"Followed by" — write it backwards.**

=== Step: Operations and determinants ===
## Working with matrices 🧠 "Row into column"
- \( B^2 \) for \( B = \begin{pmatrix} 3 & 1 \\ 5 & 2 \end{pmatrix} \) is \( \begin{pmatrix} 14 & 5 \\ 25 & 9 \end{pmatrix} \).
- 3 × 3 determinant: expand along the top row with signs \( + - + \).
- Determinant 0 means no inverse.
- Equal matrices: equate matching entries.

=== Step: Inverse and equations ===
## Solving with matrices 🧠 "Swap, change signs, divide"
- \( A^{-1} = \tfrac{1}{ad - bc}\begin{pmatrix} d & -b \\ -c & a \end{pmatrix} \).
- \( X = A^{-1}B \) solves \( AX = B \).
- Cramer's rule: \( x = \Delta_x / \Delta \), replacing the x column by the constants.
- Substitute your answers back to check.

=== Step: Linear transformations ===
## Moving points 🧠 "Coefficients make the rows"
- \( (x, y) \to (2x - y, -5x + 3y) \): matrix \( \begin{pmatrix} 2 & -1 \\ -5 & 3 \end{pmatrix} \).
- N followed by M is MN.
- Matrix from two images: (image matrix) × (point matrix)⁻¹.
- The point with a given image: multiply the image by \( A^{-1} \).

## Quick summary
- Matrix operations and determinants.
- Inverses and solving simultaneous equations.
- Linear transformations and their matrices.

## Quick revision: memory hooks
- 🧠 **Determinant "down minus up":** \( ad - bc \).
- 🧠 **2 × 2 inverse "swap the leaders, negate the others, divide by the determinant".**
- 🧠 **Multiplying "row into column", and the inside sizes must match.**
- 🧠 **A transformation acts on the point like a machine:** put x and y into each rule; as a matrix, the columns are the images of (1, 0) and (0, 1).
- 🧠 **Area scale factor = |determinant|**; determinant 0 → singular (no inverse).
"""
