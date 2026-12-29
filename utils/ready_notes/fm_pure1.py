"""Further Mathematics notes, part 1: Sets, Surds, Binary Operations,
Logical Reasoning, Functions, Polynomial Functions."""

N = {}

N['Sets'] = r"""
## Set notation
- A **set** is a well-defined collection of objects (its **elements** or **members**). \( x \in A \) means x is an element of A; \( x \notin A \) means it is not.
- A set can be listed, \( A = \{2, 4, 6, 8\} \), or described by a property (**set-builder notation**): \( A = \{x : x \text{ is an even number}, 0 < x < 10\} \).
- \( n(A) \) is the number of elements of A. The **empty set** \( \varnothing = \{\ \} \) has no elements: \( n(\varnothing) = 0 \).
- **Subset:** \( B \subseteq A \) when every element of B is in A. A set with n elements has \( 2^n \) subsets (including \( \varnothing \) and the set itself) and \( 2^n - 1 \) proper subsets.
- **Power set** \( P(A) \): the set of all subsets of A, so \( n(P(A)) = 2^{n(A)} \).
- **Example:** List the elements of \( \{x : x^2 - 5x + 6 = 0\} \).
  - **Solution:** \( (x - 2)(x - 3) = 0 \Rightarrow x = 2 \) or 3
  - **Answer:** \( \{2, 3\} \)
- **Example:** \( A = \{x : 2 < x \le 7, x \in \mathbb{Z}\} \) and \( B = \{x : x \text{ is prime}, x < 10\} \). Find \( A \cap B \).
  - **Solution:** \( A = \{3, 4, 5, 6, 7\} \), \( B = \{2, 3, 5, 7\} \)
  - **Answer:** \( A \cap B = \{3, 5, 7\} \)

## Union, intersection and complement
- **Union** \( A \cup B \): elements in A **or** B (or both). **Intersection** \( A \cap B \): elements in **both**.
- **Universal set** \( U \) (or \( \varepsilon \)): every element under discussion. **Complement** \( A' \): elements of U not in A, so \( n(A') = n(U) - n(A) \).
- **Disjoint sets:** \( A \cap B = \varnothing \) (nothing in common).
- **Difference:** \( A - B = A \cap B' \) (in A but not in B).
- **Example:** \( U = \{1, 2, \dots, 10\} \), \( A = \{1, 2, 3, 4\} \), \( B = \{3, 4, 5, 6\} \). Find \( (A \cup B)' \).
  - **Solution:** \( A \cup B = \{1, 2, 3, 4, 5, 6\} \)
  - **Answer:** \( (A \cup B)' = \{7, 8, 9, 10\} \)

## Laws of sets
- **Commutative:** \( A \cup B = B \cup A \); \( A \cap B = B \cap A \).
- **Associative:** \( (A \cup B) \cup C = A \cup (B \cup C) \); the same for \( \cap \).
- **Distributive:** \( A \cap (B \cup C) = (A \cap B) \cup (A \cap C) \); \( A \cup (B \cap C) = (A \cup B) \cap (A \cup C) \).
- **De Morgan's laws:** \( (A \cup B)' = A' \cap B' \) and \( (A \cap B)' = A' \cup B' \) — "break the bar, change the sign".
- **Identity and complement laws:** \( A \cup \varnothing = A \), \( A \cap U = A \), \( A \cup A' = U \), \( A \cap A' = \varnothing \), \( (A')' = A \).
- **Absorption:** \( A \cup (A \cap B) = A \) and \( A \cap (A \cup B) = A \).
- **Example:** Simplify \( (A \cap B') \cup (A \cap B) \).
  - **Solution:** distributive law: \( A \cap (B' \cup B) = A \cap U \)
  - **Answer:** \( A \)

## Venn diagrams with two sets
- **Formula:** \( n(A \cup B) = n(A) + n(B) - n(A \cap B) \).
- **Example:** In a class of 40, 25 study Physics, 20 study Chemistry and 8 study neither. How many study both?
  - **Formula:** \( n(P \cup C) = n(P) + n(C) - n(P \cap C) \)
  - **Given:** \( n(P \cup C) = 40 - 8 = 32 \), \( n(P) = 25 \), \( n(C) = 20 \)
  - **Solution:** \( 32 = 25 + 20 - x \)
  - **Answer:** \( x = 13 \)
- "Only A" \( = n(A) - n(A \cap B) \). Always fill the **middle first**, then work outwards.

## Venn diagrams with three sets
- **Formula:** \( n(A \cup B \cup C) = n(A) + n(B) + n(C) - n(A \cap B) - n(B \cap C) - n(A \cap C) + n(A \cap B \cap C) \).
- **Method:** put x (or the given number) in the centre; fill each "two only" region (pair total minus centre); then each "one only" region; then outside; finally use the total.
- **Example:** Of 50 students, 30 like football (F), 25 like tennis (T), 20 like volleyball (V); 12 like F and T, 10 like T and V, 8 like F and V, and 5 like all three. How many like none?
  - **Solution:** \( n(F \cup T \cup V) = 30 + 25 + 20 - 12 - 10 - 8 + 5 = 50 \)
  - **Answer:** \( 50 - 50 = 0 \) like none.
- **Probability from a Venn diagram:** \( P(A) = \dfrac{n(A)}{n(U)} \). If 25 guests chose from yam or plantain and x had both, find x from the total, then any probability is region ÷ 25.

## Past questions, step by step
- WAEC 2022: P = {multiples of 5}, Q = {multiples of 3} and R = {odd numbers} are subsets of \( \mu = \{x : 20 \le x \le 35\} \). Find \( (P \cup Q) \cap R \).
  - **Method:** list each set inside the universal set first, then do the bracket.
  - **Solution:** P = {20, 25, 30, 35}; Q = {21, 24, 27, 30, 33}; \( P \cup Q \) = {20, 21, 24, 25, 27, 30, 33, 35}; keep only the odd ones
  - **Answer:** {21, 25, 27, 33, 35}
- WAEC 2021: P = {factors of 36 divisible by 3} and Q = {even perfect squares from 0 to 36}. Find \( P \cap Q \).
  - **Solution:** factors of 36: 1, 2, 3, 4, 6, 9, 12, 18, 36; divisible by 3: P = {3, 6, 9, 12, 18, 36}; even perfect squares: Q = {0, 4, 16, 36}; common element: 36
  - **Answer:** {36}

## Common traps
- Do not count the intersection twice: subtract it once in \( n(A \cup B) \).
- "Only A" is not the same as "A": take away the overlaps.
- Number of subsets is \( 2^n \), not \( 2n \).
- \( \{0\} \) is not empty: it has one element.
- For three sets, add back the centre after subtracting the three pairs.

## Quick revision
- \( \cup \) = or, \( \cap \) = and, \( A' \) = not A, \( n(A') = n(U) - n(A) \).
- \( n(A \cup B) = n(A) + n(B) - n(A \cap B) \).
- De Morgan: \( (A \cup B)' = A' \cap B' \), \( (A \cap B)' = A' \cup B' \).
- Subsets \( 2^n \); proper subsets \( 2^n - 1 \).
- Venn diagrams: centre first, then pairs, then singles, then outside.

=== Easy ways to remember ===
## In one minute
- **Union = or, intersection = and, complement = not.**
- **Centre first in every Venn diagram.**
- **De Morgan: break the bar, change the sign.**

=== Step: Notation and subsets ===
## Writing sets 🧠 "List it, or describe it"
- Roster \( \{2, 4, 6\} \) or builder \( \{x : x \text{ even}, x < 8\} \).
- Solve the property first: \( \{x : x^2 = 9\} = \{-3, 3\} \).
- n elements give \( 2^n \) subsets: a set of 4 has 16 subsets and 15 proper subsets.
- \( \varnothing \) is a subset of every set, and every set is a subset of itself.

=== Step: Laws and De Morgan ===
## Laws of sets 🧠 "Break the bar, change the sign"
- \( (A \cup B)' = A' \cap B' \) and \( (A \cap B)' = A' \cup B' \).
- Distributive: \( A \cap (B \cup C) = (A \cap B) \cup (A \cap C) \).
- \( A \cup A' = U \), \( A \cap A' = \varnothing \), \( (A')' = A \).
- Simplify by grouping the same set, then use \( B \cup B' = U \).

=== Step: Venn diagram problems ===
## Counting with Venn diagrams 🧠 "Middle, pairs, singles, outside"
- Two sets: \( n(A \cup B) = n(A) + n(B) - n(A \cap B) \).
- Three sets: add the singles, subtract the pairs, add back the centre.
- Put x in the unknown region, write every region in terms of x, add to the total.
- Probability = region count ÷ total in U.

## Quick summary
- Notation, subsets and power sets.
- Union, intersection, complement and the laws of sets.
- Two- and three-set Venn diagram problems.

## Quick revision: memory hooks
- 🧠 **"List first, combine later":** write out every set inside the universal set before using ∪, ∩ or ′.
- 🧠 **"Cup collects (∪), cap catches only the common (∩)."**
- 🧠 **De Morgan — "break the bar, change the sign":** \( (A \cup B)' = A' \cap B' \).
- 🧠 **\( n(A \cup B) = n(A) + n(B) - n(A \cap B) \)** — "add, then take off the double count".
- 🧠 **A set with n elements has \( 2^n \) subsets** — each element is either in or out.
"""

N['Surds'] = r"""
## What a surd is
- A **surd** is an irrational root that cannot be simplified to a whole number or fraction: \( \sqrt2, \sqrt3, \sqrt[3]{5} \). \( \sqrt9 = 3 \) is not a surd.
- **Simplest form:** take out the largest square factor: \( \sqrt{72} = \sqrt{36 \times 2} = 6\sqrt2 \); \( \sqrt{75} = 5\sqrt3 \); \( \sqrt{48} = 4\sqrt3 \).

## Rules of surds
- \( \sqrt a \times \sqrt b = \sqrt{ab} \); \( \dfrac{\sqrt a}{\sqrt b} = \sqrt{\dfrac{a}{b}} \); \( \sqrt a \times \sqrt a = a \).
- Only **like surds** add: \( 3\sqrt2 + 5\sqrt2 = 8\sqrt2 \), but \( \sqrt2 + \sqrt3 \) stays as it is.
- \( \sqrt{a + b} \ne \sqrt a + \sqrt b \).
- **Example:** Simplify \( \sqrt{50} + \sqrt{18} - \sqrt{8} \).
  - **Solution:** \( 5\sqrt2 + 3\sqrt2 - 2\sqrt2 \)
  - **Answer:** \( 6\sqrt2 \)
- **Example:** Expand \( (2 + \sqrt3)(4 - 2\sqrt3) \).
  - **Solution:** \( 8 - 4\sqrt3 + 4\sqrt3 - 2 \times 3 \)
  - **Answer:** \( 2 \)
- **Squares:** \( (a + \sqrt b)^2 = a^2 + 2a\sqrt b + b \); \( (\sqrt a + \sqrt b)(\sqrt a - \sqrt b) = a - b \).

## Rationalising the denominator
- Multiply top and bottom by the **conjugate** of the denominator, so the bottom becomes a whole number (difference of two squares).
- \( \dfrac{1}{\sqrt a} = \dfrac{\sqrt a}{a} \); \( \dfrac{1}{a + \sqrt b} = \dfrac{a - \sqrt b}{a^2 - b} \); \( \dfrac{1}{\sqrt a - \sqrt b} = \dfrac{\sqrt a + \sqrt b}{a - b} \).
- **Example:** Express \( \dfrac{5 + \sqrt2}{3 - \sqrt2} \) in the form \( a + b\sqrt2 \).
  - **Solution:** \( \dfrac{(5 + \sqrt2)(3 + \sqrt2)}{9 - 2} = \dfrac{15 + 5\sqrt2 + 3\sqrt2 + 2}{7} = \dfrac{17 + 8\sqrt2}{7} \)
  - **Answer:** \( \dfrac{17}{7} + \dfrac{8}{7}\sqrt2 \)
- **Example:** Simplify \( \dfrac{\sqrt{75} - 3}{\sqrt3 + 1} \).
  - **Solution:** \( \dfrac{(5\sqrt3 - 3)(\sqrt3 - 1)}{3 - 1} = \dfrac{15 - 5\sqrt3 - 3\sqrt3 + 3}{2} = \dfrac{18 - 8\sqrt3}{2} \)
  - **Answer:** \( 9 - 4\sqrt3 \)
- **Two fractions:** rationalise each one (or use a common denominator). \( \dfrac{2}{1 + \sqrt2} - \dfrac{2}{1 - \sqrt2} = 2(\sqrt2 - 1) + 2(1 + \sqrt2) = 4\sqrt2 \).

## Equality of surds
- If \( a + b\sqrt c = p + q\sqrt c \) (a, b, p, q rational, \( \sqrt c \) a surd) then \( a = p \) and \( b = q \): compare the rational parts and the surd parts.
- **Example:** Find p if \( \left(p + \tfrac12\sqrt3\right)(1 - \sqrt3)^2 = 3 - \sqrt3 \).
  - **Solution:** \( (1 - \sqrt3)^2 = 4 - 2\sqrt3 \), so \( p + \tfrac12\sqrt3 = \dfrac{3 - \sqrt3}{4 - 2\sqrt3} = \dfrac{(3 - \sqrt3)(4 + 2\sqrt3)}{16 - 12} = \dfrac{6 + 2\sqrt3}{4} \)
  - **Answer:** \( p = \tfrac32 \)

## Square root of a surd and surd equations
- \( \sqrt{a + 2\sqrt b} = \sqrt x + \sqrt y \) where \( x + y = a \) and \( xy = b \): \( \sqrt{5 + 2\sqrt6} = \sqrt3 + \sqrt2 \).
- **Surd equations:** isolate one root, square, repeat, and **check every answer** in the original equation (squaring can bring in false roots).
- **Example:** Solve \( \sqrt{4x - 3} - \sqrt{2x - 5} = 2 \).
  - **Solution:** \( \sqrt{4x - 3} = 2 + \sqrt{2x - 5} \Rightarrow 4x - 3 = 4 + 4\sqrt{2x - 5} + 2x - 5 \Rightarrow 2x - 2 = 4\sqrt{2x - 5} \Rightarrow (x - 1)^2 = 4(2x - 5) \Rightarrow x^2 - 10x + 21 = 0 \)
  - **Answer:** \( x = 3 \) or \( x = 7 \) (both check).

## Past questions, step by step
- WAEC 2008: Simplify \( \dfrac{\sqrt3 + \sqrt{48}}{\sqrt6} \).
  - **Method:** simplify each surd (take out square factors), collect like surds, then rationalise.
  - **Solution:** \( \sqrt{48} = \sqrt{16 \times 3} = 4\sqrt3 \); top \( = 5\sqrt3 \); \( \dfrac{5\sqrt3}{\sqrt6} = \dfrac{5}{\sqrt2} \); \( = \dfrac{5\sqrt2}{2} \)
  - **Answer:** \( \dfrac{5\sqrt2}{2} \)
- WAEC 2011: Evaluate \( \dfrac{1}{1 - \sin 60°} \) in surd form.
  - **Solution:** \( \sin 60° = \tfrac{\sqrt3}{2} \); \( \dfrac{1}{1 - \frac{\sqrt3}{2}} = \dfrac{2}{2 - \sqrt3} \); multiply top and bottom by \( 2 + \sqrt3 \): \( \dfrac{2(2 + \sqrt3)}{4 - 3} \); \( = 4 + 2\sqrt3 \)
  - **Answer:** \( 4 + 2\sqrt3 \)
- WAEC 2006: \( (\sqrt3 - 5\sqrt2)(\sqrt3 + \sqrt2) = p + q\sqrt6 \). Find q.
  - **Solution:** expand: \( 3 + \sqrt6 - 5\sqrt6 - 10 \); \( = -7 - 4\sqrt6 \)
  - **Answer:** q = −4
- WAEC 2016: Find cos 75° in surd form.
  - **Formula:** \( \cos(A + B) = \cos A\cos B - \sin A\sin B \)
  - **Solution:** \( \cos(45° + 30°) = \tfrac{\sqrt2}{2} \cdot \tfrac{\sqrt3}{2} - \tfrac{\sqrt2}{2} \cdot \tfrac12 \); \( = \tfrac{\sqrt2}{4}(\sqrt3 - 1) \)
  - **Answer:** \( \dfrac{\sqrt2}{4}(\sqrt3 - 1) \)

## Common traps
- \( \sqrt{a + b} \ne \sqrt a + \sqrt b \).
- The conjugate of \( 3 - \sqrt2 \) is \( 3 + \sqrt2 \): change only the middle sign.
- \( (2\sqrt3)^2 = 12 \), not 6.
- Always check the roots of a surd equation.
- Simplify every surd first: \( \sqrt{48} - \sqrt{27} = 4\sqrt3 - 3\sqrt3 = \sqrt3 \).

## Quick revision
- Take out square factors; add only like surds.
- Rationalise with the conjugate: \( (a + \sqrt b)(a - \sqrt b) = a^2 - b \).
- Compare rational and surd parts to find unknowns.
- Square both sides carefully and check.

=== Easy ways to remember ===
## In one minute
- **Pull out the biggest square.**
- **Conjugate: flip the middle sign.**
- **Rational with rational, surd with surd.**

=== Step: Simplifying surds ===
## Simplest form 🧠 "Find the biggest square"
- \( \sqrt{72} = 6\sqrt2 \), \( \sqrt{75} = 5\sqrt3 \), \( \sqrt{48} = 4\sqrt3 \), \( \sqrt{27} = 3\sqrt3 \).
- Add or subtract only like surds after simplifying each one.
- Multiply: \( \sqrt a \sqrt b = \sqrt{ab} \), and \( \sqrt a \sqrt a = a \).
- Expand brackets like algebra and collect the surd terms together.

=== Step: Rationalising ===
## Clearing the root from the bottom 🧠 "Flip the middle sign"
- \( \dfrac{1}{a + \sqrt b} \) times \( \dfrac{a - \sqrt b}{a - \sqrt b} \) gives bottom \( a^2 - b \).
- \( \dfrac{5 + \sqrt2}{3 - \sqrt2} = \dfrac{17 + 8\sqrt2}{7} \).
- \( \dfrac{\sqrt{75} - 3}{\sqrt3 + 1} = 9 - 4\sqrt3 \).
- For a difference of two fractions, rationalise each and then combine.

=== Step: Equal surds and surd equations ===
## Comparing parts 🧠 "Rational with rational, surd with surd"
- \( a + b\sqrt c = p + q\sqrt c \) gives \( a = p \), \( b = q \).
- \( \sqrt{5 + 2\sqrt6} = \sqrt3 + \sqrt2 \) because 3 + 2 = 5 and 3 × 2 = 6.
- Equations: isolate a root, square, repeat, then test every answer.
- A root that fails the original equation is rejected.

## Quick summary
- Simplifying and combining surds.
- Rationalising denominators with the conjugate.
- Equal surds and equations with roots.

## Quick revision: memory hooks
- 🧠 **"Hunt the biggest square":** \( \sqrt{48} = \sqrt{16 \times 3} = 4\sqrt3 \); only **like surds** add.
- 🧠 **"Conjugate kills the root":** \( (a + \sqrt b)(a - \sqrt b) = a^2 - b \) — change the middle sign to rationalise.
- 🧠 **FOIL for surd brackets:** First, Outer, Inner, Last; \( \sqrt a \times \sqrt a = a \).
- 🧠 **Exact trig values become surds:** 30°, 45°, 60° and their sums (75° = 45° + 30°, 15° = 45° − 30°).
"""

N['Binary Operations'] = r"""
## What a binary operation is
- A **binary operation** \( \ast \) on a set S combines two elements of S to give one result: e.g. \( a \ast b = a + b - ab \) on the real numbers \( \mathbb{R} \).
- **Evaluate** by substituting carefully, the first number for a and the second for b.
- **Example:** \( m \ast n = \dfrac{m^2 - n^2}{2mn} \). Find \( -3 \ast 2 \).
  - **Solution:** \( \dfrac{9 - 4}{2(-3)(2)} = \dfrac{5}{-12} \)
  - **Answer:** \( -\dfrac{5}{12} \)
- **Example:** \( a \Delta b = a^3 - b^3 \). Find \( (\sqrt3 + \sqrt2) \Delta (\sqrt3 - \sqrt2) \).
  - **Formula:** \( a^3 - b^3 = (a - b)(a^2 + ab + b^2) \)
  - **Given:** \( a - b = 2\sqrt2 \), \( ab = 3 - 2 = 1 \), \( a^2 + b^2 = 2(3 + 2) = 10 \)
  - **Solution:** \( 2\sqrt2 (10 + 1) \)
  - **Answer:** \( 22\sqrt2 \)

## Properties
- **Closure:** S is closed under \( \ast \) if \( a \ast b \in S \) for all a, b in S. Integers are closed under subtraction; natural numbers are not (3 − 5 = −2).
- **Commutative:** \( a \ast b = b \ast a \) for all a, b. Test by swapping a and b in the rule. \( a \ast b = a + b + 2 \) is commutative; \( a \ast b = a - 2b \) is not.
- **Associative:** \( (a \ast b) \ast c = a \ast (b \ast c) \). Work out both sides in general (or test with numbers to disprove).
- **Example:** Show whether \( m \ast n = m + n + 2 \) is associative.
  - **Solution:** \( (m \ast n) \ast p = (m + n + 2) + p + 2 = m + n + p + 4 \); \( m \ast (n \ast p) = m + (n + p + 2) + 2 = m + n + p + 4 \)
  - **Answer:** equal, so \( \ast \) is associative.
- **Distributive:** \( \ast \) is distributive over \( \circ \) if \( a \ast (b \circ c) = (a \ast b) \circ (a \ast c) \). Ordinary multiplication is distributive over addition.

## Identity element
- The **identity** e satisfies \( a \ast e = e \ast a = a \) for every a.
- **Method:** set \( a \ast e = a \) and solve for e (e must not depend on a).
- **Example:** \( m \ast n = m + n + 2 \). Find the identity.
  - **Solution:** \( m + e + 2 = m \)
  - **Answer:** \( e = -2 \)
- **Example:** \( p \ast q = p + q - \dfrac{pq}{2} \). Identity: \( p + e - \dfrac{pe}{2} = p \Rightarrow e\left(1 - \dfrac p2\right) = 0 \Rightarrow e = 0 \).

## Inverse element
- The **inverse** \( a^{-1} \) of a satisfies \( a \ast a^{-1} = e \). Find e first, then solve.
- **Example:** \( m \ast n = m + n + 2 \), \( e = -2 \). Find the inverse of n.
  - **Solution:** \( n + n^{-1} + 2 = -2 \)
  - **Answer:** \( n^{-1} = -n - 4 \)
- **Example:** \( p \ast q = p + q - \dfrac{pq}{2} \), identity 0. Inverse of −1: \( -1 + q + \dfrac q2 = 0 \Rightarrow \dfrac{3q}{2} = 1 \Rightarrow q = \dfrac23 \).

## Operation tables
- For a finite set such as \( T = \{-2, -1, 1, 2\} \), complete the table with the rule: row element first, column element second.
- **Example:** \( p \ast q = p^2 + 2pq - q^2 \): \( -2 \ast 1 = 4 - 4 - 1 = -1 \); \( 2 \ast -1 = 4 - 4 - 1 = -1 \).
- **Reading a table:** commutative if the table is symmetric about the leading diagonal; the identity is the element whose row repeats the column headings; a is its own inverse where e appears on the diagonal.
- **Truth sets:** solve equations such as \( m \ast 7 = m \ast 4 \) by writing both sides with the rule.

## Past questions, step by step
- WAEC 2008: \( a \ast b = a^2 + b + ab \). Find x if \( 5 \ast x = 37 \).
  - **Solution:** \( 5 \ast x = 25 + x + 5x \); \( 25 + 6x = 37 \); \( 6x = 12 \Rightarrow x = 2 \)
  - **Answer:** x = 2
- WAEC 2007: \( x \ast y = 3x + 3y - xy \). Find the identity element in terms of x.
  - **Formula:** e is the identity when \( x \ast e = x \)
  - **Solution:** \( 3x + 3e - xe = x \); \( 3e - xe = -2x \); \( e(3 - x) = -2x \); \( e = \dfrac{-2x}{3 - x} = \dfrac{2x}{x - 3} \)
  - **Answer:** \( e = \dfrac{2x}{x - 3},\ x \ne 3 \)
- WAEC 2022: \( x \,\Delta\, y = \sqrt{x + y - \tfrac{xy}{4}} \). Find \( 4 \,\Delta\, 3 \).
  - **Solution:** \( \sqrt{4 + 3 - \tfrac{12}{4}} = \sqrt{7 - 3} = \sqrt4 = 2 \)
  - **Answer:** 2
- WAEC 2024: \( x \ast y = \dfrac{y^2 - x^2}{2xy} \). Evaluate \( -3 \ast 2 \).
  - **Solution:** top: \( 4 - 9 = -5 \); bottom: \( 2(-3)(2) = -12 \); \( \dfrac{-5}{-12} = \dfrac{5}{12} \)
  - **Answer:** \( \dfrac{5}{12} \)
  - **Watch out:** here it is \( y^2 - x^2 \) (second minus first) — copy the order exactly.

## Common traps
- Order matters: \( a \ast b \) puts a first in the formula.
- An identity that depends on a is not an identity.
- Find the identity before any inverse.
- One counter-example is enough to show a property fails; a proof needs general letters.
- Watch for excluded values (e.g. \( m, n \neq 0 \) when they appear in a denominator).

## Quick revision
- Closure, commutative (swap), associative (bracket both ways), distributive.
- Identity: \( a \ast e = a \). Inverse: \( a \ast a^{-1} = e \).
- Tables: symmetric means commutative; diagonal e means self-inverse.

=== Easy ways to remember ===
## In one minute
- **Substitute first into a, second into b.**
- **Identity leaves a alone; inverse brings back the identity.**
- **Swap to test commutative, bracket both ways for associative.**

=== Step: Working out an operation ===
## Using the rule 🧠 "First into a, second into b"
- \( m \ast n = \dfrac{m^2 - n^2}{2mn} \): \( -3 \ast 2 = -\dfrac{5}{12} \).
- Work inner brackets first: \( (2 \ast 3) \ast 1 \) means find \( 2 \ast 3 \) then use it.
- Use identities for surds: \( a^3 - b^3 = (a - b)(a^2 + ab + b^2) \).
- Fill tables row by row using the same rule.

=== Step: Properties ===
## Testing properties 🧠 "Swap for commutative, regroup for associative"
- Commutative: compare \( a \ast b \) with \( b \ast a \).
- Associative: expand \( (a \ast b) \ast c \) and \( a \ast (b \ast c) \) and compare.
- Closed: every answer stays inside the set.
- A table is commutative when it is a mirror image across the diagonal.

=== Step: Identity and inverse ===
## e and the inverse 🧠 "e leaves a alone"
- Solve \( a \ast e = a \): for \( m + n + 2 \), e = −2.
- Solve \( a \ast a^{-1} = e \): inverse of n is \( -n - 4 \).
- For \( p + q - \tfrac{pq}{2} \): e = 0 and the inverse of −1 is \( \tfrac23 \).
- Check: the identity must not contain a.

## Quick summary
- Evaluating binary operations.
- Closure, commutative, associative and distributive properties.
- Identity elements, inverses and operation tables.

## Quick revision: memory hooks
- 🧠 **"Copy the rule, swap the letters":** first number for the first letter, second for the second.
- 🧠 **Identity "changes nothing":** solve \( a \ast e = a \) for e. **Inverse "returns to e":** solve \( a \ast a^{-1} = e \).
- 🧠 **"Find e before the inverse"** — the inverse equation needs e.
- 🧠 **Commutative test: swap a and b in the rule** — same expression → commutative.
- 🧠 **Negatives in brackets:** \( (-3)^2 = 9 \), but \( -3^2 = -9 \).
"""

N['Logical Reasoning'] = r"""
## Statements
- A **statement** (proposition) is a sentence that is either true (T) or false (F), not both: "7 is prime" is true; "Close the door" is not a statement.
- Statements are named by letters p, q, r. **Negation** \( \sim p \) ("not p") has the opposite truth value.
- **Compound statements:** conjunction \( p \wedge q \) ("p and q"), disjunction \( p \vee q \) ("p or q"), implication \( p \Rightarrow q \) ("if p then q"), and bi-implication \( p \Leftrightarrow q \) ("p if and only if q").

## Truth tables
- \( p \wedge q \) is true only when **both** are true.
- \( p \vee q \) is false only when **both** are false.
- \( p \Rightarrow q \) is false only when p is true and q is false (a true promise cannot lead to a false result).
- \( p \Leftrightarrow q \) is true when p and q have the **same** value.
- With n simple statements a truth table has \( 2^n \) rows.

\[ \begin{array}{|c|c|c|c|c|c|} \hline p & q & p \wedge q & p \vee q & p \Rightarrow q & p \Leftrightarrow q \\ \hline T & T & T & T & T & T \\ \hline T & F & F & T & F & F \\ \hline F & T & F & T & T & F \\ \hline F & F & F & F & T & T \\ \hline \end{array} \]

- **Example:** Write the truth values of \( \sim p \vee q \).
  - **Solution:** \( \sim p \) is F, F, T, T; or-ing with q (T, F, T, F) gives T, F, T, T
  - **Answer:** the same column as \( p \Rightarrow q \), so \( p \Rightarrow q \equiv \sim p \vee q \).
- A **tautology** is always true (e.g. \( p \vee \sim p \)); a **contradiction** is always false (e.g. \( p \wedge \sim p \)).

## Converse, inverse and contrapositive
- For \( p \Rightarrow q \): **converse** \( q \Rightarrow p \); **inverse** \( \sim p \Rightarrow \sim q \); **contrapositive** \( \sim q \Rightarrow \sim p \).
- The **contrapositive is equivalent** to the original statement; the converse and inverse are not (but they are equivalent to each other).
- **Example:** "If it rains, the ground is wet." Contrapositive: "If the ground is not wet, it did not rain."
- **Negating compound statements (De Morgan):** \( \sim(p \wedge q) \equiv \sim p \vee \sim q \); \( \sim(p \vee q) \equiv \sim p \wedge \sim q \); \( \sim(p \Rightarrow q) \equiv p \wedge \sim q \).

## Valid arguments and deductions
- An argument is **valid** when the conclusion must be true whenever all the premises are true.
- **Modus ponens:** \( p \Rightarrow q \), p, therefore q.
- **Modus tollens:** \( p \Rightarrow q \), \( \sim q \), therefore \( \sim p \).
- **Chain rule (syllogism):** \( p \Rightarrow q \) and \( q \Rightarrow r \) give \( p \Rightarrow r \).
- **Example:** "All good students pass. Ada is a good student." Conclusion: Ada passes (valid).
- **Fallacies:** "If p then q; q; so p" (affirming the consequent) is not valid. "All birds fly; a bat flies; so a bat is a bird" is invalid.
- **Example:** p: "x is even", q: "x² is even". Given \( p \Rightarrow q \) and "x² is odd", deduce: x is odd (modus tollens).

## Sets and logic
- Logic matches sets: \( \wedge \leftrightarrow \cap \), \( \vee \leftrightarrow \cup \), \( \sim \leftrightarrow ' \), \( p \Rightarrow q \leftrightarrow P \subseteq Q \).
- "All A are B" is drawn as A inside B; "No A is B" as two separate circles; "Some A are B" as overlapping circles.

## Past questions, step by step
- WAEC 2024: p is true and q is false. Which is false: \( [(p \Rightarrow q) \wedge q] \) joined to q by ⇒, ⇔, ∧ or ∨ with ~q?
  - **Method:** work out the inside bracket once, then test each option.
  - **Solution:** \( p \Rightarrow q \): T ⇒ F = **F**; \( F \wedge q = F \wedge F = F \); call it B = F; \( B \Rightarrow q \): F ⇒ F = T; \( B \Leftrightarrow q \): F ⇔ F = T; \( B \wedge q \): F ∧ F = **F**; \( B \vee \sim q \): F ∨ T = T
  - **Answer:** \( [(p \Rightarrow q) \wedge q] \wedge q \)
- WAEC 2009: \( p \Rightarrow q \). Which is a valid conclusion?
  - **Fact:** a statement and its **contrapositive** always say the same thing.
  - **Answer:** \( \sim q \Rightarrow \sim p \)
  - **Watch out:** the converse (\( q \Rightarrow p \)) and the inverse (\( \sim p \Rightarrow \sim q \)) are **not** valid.
- WAEC 2021: x: Benita is polite; y: she is neat; z: she is intelligent. Symbolise "Benita is neat if and only if she is neither polite nor intelligent".
  - **Solution:** "if and only if" → ⇔; "neither x nor z" → \( \sim x \wedge \sim z \)
  - **Answer:** \( y \Leftrightarrow (\sim x \wedge \sim z) \)
- WAEC 2019: p: birds fly; q: the sky is blue; r: the grass is green. Symbolise "If the grass is green and the sky is not blue, then the birds do not fly".
  - **Solution:** the "if" part: \( r \wedge \sim q \); the "then" part: \( \sim p \)
  - **Answer:** \( (r \wedge \sim q) \to \sim p \)

## Common traps
- \( p \Rightarrow q \) is **true** when p is false, whatever q is.
- The converse is not the same as the original.
- "Not (p and q)" is "not p **or** not q".
- A conclusion can be true while the argument is still invalid.

## Quick revision
- And: both true. Or: at least one true. Implies: false only T → F. Iff: same values.
- \( p \Rightarrow q \equiv \sim q \Rightarrow \sim p \equiv \sim p \vee q \).
- Valid forms: modus ponens, modus tollens, chain rule.
- \( 2^n \) rows in a truth table.

=== Easy ways to remember ===
## In one minute
- **Implication is false only when true leads to false.**
- **Contrapositive: swap and negate both — always equivalent.**
- **De Morgan: not-and becomes or-not.**

=== Step: Statements and connectives ===
## Building compound statements 🧠 "And needs both, or needs one"
- \( p \wedge q \): true only when both are true.
- \( p \vee q \): false only when both are false.
- \( \sim p \) flips the truth value.
- \( p \Leftrightarrow q \): true when p and q agree.

=== Step: Implications ===
## If … then 🧠 "Only T → F is false"
- \( p \Rightarrow q \) fails only when p is true and q is false.
- Converse \( q \Rightarrow p \) and inverse \( \sim p \Rightarrow \sim q \) are not equivalent to it.
- Contrapositive \( \sim q \Rightarrow \sim p \) always is.
- \( p \Rightarrow q \) has the same truth table as \( \sim p \vee q \).

=== Step: Valid arguments ===
## Drawing conclusions 🧠 "Ponens: p gives q. Tollens: not q gives not p"
- Modus ponens: \( p \Rightarrow q \) and p give q.
- Modus tollens: \( p \Rightarrow q \) and \( \sim q \) give \( \sim p \).
- Chain: \( p \Rightarrow q \), \( q \Rightarrow r \) give \( p \Rightarrow r \).
- Affirming q to conclude p is a fallacy.

## Quick summary
- Statements, negation and connectives.
- Truth tables, tautologies and equivalences.
- Converse, contrapositive and valid deductions.

## Quick revision: memory hooks
- 🧠 **"An arrow only fails when True leads to False":** T ⇒ F is the **only** false implication.
- 🧠 **"AND needs both, OR needs one":** ∧ is true only when both are true; ∨ is false only when both are false.
- 🧠 **"If and only if = same truth":** ⇔ is true when both sides match.
- 🧠 **"Contrapositive: flip AND negate"** — \( \sim q \Rightarrow \sim p \) is the same as \( p \Rightarrow q \).
- 🧠 **Words to symbols:** "but", "although", "and" → ∧; "neither … nor" → \( \sim \cdot \wedge \sim \cdot \); "unless" → ∨.
"""

N['Functions'] = r"""
## Mappings and functions
- A **mapping** (relation) links elements of a set X (the **domain**) to elements of a set Y (the **co-domain**). The **image** of x is f(x); the set of all images is the **range** (a subset of the co-domain).
- A **function** maps every element of the domain to **exactly one** image.
- **Types:** **one-to-one** (injective): different x give different images; **onto** (surjective): every element of the co-domain is an image; **one-to-one correspondence** (bijective): both; **identity** \( f(x) = x \); **constant** \( f(x) = c \).
- **Example:** \( f : x \to x^2 + 1 \) on \( \{-2, -1, 0, 1, 2\} \). Range?
  - **Solution:** images 5, 2, 1, 2, 5
  - **Answer:** range \( \{1, 2, 5\} \); f is not one-to-one (−1 and 1 share 2).

## Domain and range of real functions
- Exclude values that make a **denominator zero** or the inside of a **square root negative**.
- \( f(x) = \dfrac{x - 3}{2x - 1} \): domain \( x \neq \tfrac12 \). \( g(x) = \sqrt{x - 4} \): domain \( x \ge 4 \).
- The range of \( f(x) = x^2 + 1 \) on \( \mathbb{R} \) is \( f(x) \ge 1 \).
- **Evaluating:** \( f(x + 2) = 6x^2 + 5x - 8 \); for f(5) put \( x + 2 = 5 \), so \( x = 3 \): \( f(5) = 54 + 15 - 8 = 61 \).

## Inverse functions
- \( f^{-1} \) undoes f: if \( f(a) = b \) then \( f^{-1}(b) = a \). Only a one-to-one function has an inverse.
- **Method:** write \( y = f(x) \), make x the subject, then swap x and y.
- **Example:** Find \( h^{-1} \) if \( h(x) = \dfrac{1}{x + 2} \).
  - **Solution:** \( y = \dfrac{1}{x + 2} \Rightarrow x + 2 = \dfrac1y \Rightarrow x = \dfrac1y - 2 \)
  - **Answer:** \( h^{-1}(x) = \dfrac1x - 2 = \dfrac{1 - 2x}{x} \), \( x \neq 0 \)
- **Example:** \( g(x) = 5 - 3x \). Find \( g^{-1}(2) \).
  - **Solution:** solve \( 5 - 3x = 2 \)
  - **Answer:** \( g^{-1}(2) = 1 \)
- **Example:** \( f^{-1}(x) = \dfrac{5x - 6}{4 - x} \). Find f(x): set \( y = \dfrac{5x - 6}{4 - x} \Rightarrow 4y - xy = 5x - 6 \Rightarrow x(5 + y) = 4y + 6 \), so \( f(x) = \dfrac{4x + 6}{x + 5} \).
- The domain of \( f^{-1} \) is the range of f; the graph of \( f^{-1} \) is the reflection of f in \( y = x \).
- **Shortcut for** \( f(x) = \dfrac{ax + b}{cx + d} \): \( f^{-1}(x) = \dfrac{-dx + b}{cx - a} \) (swap a and d, change their signs).

## Composite functions
- \( f \circ g (x) = f(g(x)) \): do g **first**, then f. Usually \( f \circ g \neq g \circ f \).
- **Example:** \( g(x) = x^2 - 2 \), \( h(x) = \dfrac{1}{x + 2} \). Find \( g \circ h(-\tfrac12) \).
  - **Solution:** \( h(-\tfrac12) = \dfrac{1}{1.5} = \dfrac23 \); \( g\left(\dfrac23\right) = \dfrac49 - 2 \)
  - **Answer:** \( -\dfrac{14}{9} \)
- **Example:** \( f(x) = \dfrac{x - 3}{2x - 1} \), \( g(x) = \dfrac{x - 1}{x + 1} \). Find \( g \circ f \).
  - **Solution:** \( g(f(x)) = \dfrac{\frac{x - 3}{2x - 1} - 1}{\frac{x - 3}{2x - 1} + 1} = \dfrac{x - 3 - 2x + 1}{x - 3 + 2x - 1} \)
  - **Answer:** \( g \circ f(x) = \dfrac{-x - 2}{3x - 4} \)
- \( (f \circ g)^{-1} = g^{-1} \circ f^{-1} \) (undo in reverse order).

## Past questions, step by step
- WAEC 2008: \( f : x \to \dfrac{x + 3}{x - 2},\ x \ne 2 \). Find \( f^{-1} \).
  - **Method:** write y = f(x), swap to make x the subject, then rename.
  - **Solution:** \( y = \dfrac{x + 3}{x - 2} \); \( xy - 2y = x + 3 \); \( xy - x = 2y + 3 \); \( x(y - 1) = 2y + 3 \); \( x = \dfrac{2y + 3}{y - 1} \)
  - **Answer:** \( f^{-1} : x \to \dfrac{2x + 3}{x - 1},\ x \ne 1 \)
- WAEC 2011: \( f : x \to x^2 - x - 6 \) and \( g : x \to x - 1 \). Find \( f \circ g(3) \).
  - **Method:** \( f \circ g \) means g first, then f.
  - **Solution:** \( g(3) = 2 \); \( f(2) = 4 - 2 - 6 = -4 \)
  - **Answer:** −4
- WAEC 2025: \( f(x) = \dfrac{1}{2 - x} \). Find \( f^{-1}\left(-\tfrac12\right) \).
  - **Shortcut:** \( f^{-1}(a) \) is the x that makes f(x) = a.
  - **Solution:** \( \dfrac{1}{2 - x} = -\dfrac12 \); \( 2 - x = -2 \); \( x = 4 \)
  - **Answer:** 4
- WAEC 2010: The domain of \( g(x) = x^2 + 3x - 5 \) is {factors of 6}. Find the range.
  - **Solution:** domain {1, 2, 3, 6}; g(1) = −1; g(2) = 5; g(3) = 13; g(6) = 49
  - **Answer:** {−1, 5, 13, 49}

## Common traps
- \( f^{-1}(x) \) is not \( \dfrac{1}{f(x)} \).
- In \( f \circ g \), the function written **nearest x acts first**.
- State excluded values in the domain.
- A many-to-one function (like \( x^2 \) on \( \mathbb{R} \)) has no inverse unless the domain is restricted.

## Quick revision
- Domain: allowed inputs; range: actual outputs.
- Inverse: y = f(x), make x the subject, swap.
- Composite: inner first.
- One-to-one, onto, identity and constant mappings.

=== Easy ways to remember ===
## In one minute
- **Inverse: make x the subject, then swap.**
- **Composite: the inside function goes first.**
- **No zero denominators, no negative square roots.**

=== Step: Domain, range and types ===
## What goes in, what comes out 🧠 "Domain in, range out"
- Exclude the x that makes a denominator zero: \( \dfrac{x - 3}{2x - 1} \), \( x \neq \tfrac12 \).
- One-to-one: no two inputs share an image; onto: every co-domain element is used.
- Range of \( x^2 + 1 \) is \( y \ge 1 \).
- To find f(5) from f(x + 2), set x + 2 = 5.

=== Step: Inverse functions ===
## Undoing a function 🧠 "Make x the subject, then swap"
- \( h(x) = \dfrac{1}{x + 2} \) gives \( h^{-1}(x) = \dfrac{1 - 2x}{x} \).
- \( g^{-1}(2) \): solve g(x) = 2.
- For \( \dfrac{ax + b}{cx + d} \) swap a and d and change their signs.
- The domain of the inverse is the range of f.

=== Step: Composite functions ===
## Function of a function 🧠 "Nearest x acts first"
- \( g \circ h(x) = g(h(x)) \): find h first.
- Clear small fractions by multiplying top and bottom by the common denominator.
- \( f \circ g \) and \( g \circ f \) are usually different.
- \( (f \circ g)^{-1} = g^{-1} \circ f^{-1} \).

## Quick summary
- Domain, co-domain, range and types of mappings.
- Inverse functions and how to find them.
- Composite functions.

## Quick revision: memory hooks
- 🧠 **"f∘g: read right to left"** — g acts first, then f.
- 🧠 **Inverse "swap and solve":** y = f(x), make x the subject, then rename y as x.
- 🧠 **"Inverse at a number? Don't find the formula"** — solve f(x) = that number.
- 🧠 **Domain = what may go in; range = what comes out.** Forbidden inputs: a zero bottom, a negative under a square root.
- 🧠 **One-to-one = "no two inputs share an output"** (horizontal-line test).
"""

N['Polynomial Functions'] = r"""
## Linear functions and linear programming
- A **linear function** \( f(x) = mx + c \) has a straight-line graph, gradient m, y-intercept c.
- **Linear inequalities:** solve like equations but **reverse the sign** when multiplying or dividing by a negative number.
- **Linear programming:** turn the conditions into inequalities, shade the unwanted side of each boundary line, and test the **corner points** of the feasible region in the objective function to find the maximum or minimum.
- **Simultaneous linear equations:** elimination, substitution, matrices or determinants (Cramer's rule).

## Quadratic functions
- \( f(x) = ax^2 + bx + c \): a parabola, opening up when \( a > 0 \) (minimum) and down when \( a < 0 \) (maximum). The line of symmetry is \( x = -\dfrac{b}{2a} \).
- **Completing the square:** \( ax^2 + bx + c = a(x - h)^2 + k \); the turning point is (h, k).
- **Example:** Express \( 3x^2 - 6x + 10 \) as \( a(x - b)^2 + c \) and state its minimum value.
  - **Solution:** \( 3(x^2 - 2x) + 10 = 3[(x - 1)^2 - 1] + 10 = 3(x - 1)^2 + 7 \)
  - **Answer:** minimum value 7 when \( x = 1 \).
- **Quadratic formula:** \( x = \dfrac{-b \pm \sqrt{b^2 - 4ac}}{2a} \).
- **Discriminant** \( D = b^2 - 4ac \): \( D > 0 \) two real distinct roots; \( D = 0 \) equal roots; \( D < 0 \) no real roots. Real roots need \( D \ge 0 \).
- **Example:** Find p if \( 4x^2 - px + 1 = 0 \) has real roots.
  - **Solution:** \( p^2 - 16 \ge 0 \)
  - **Answer:** \( p \le -4 \) or \( p \ge 4 \)

## Sum and product of roots
- If α and β are the roots of \( ax^2 + bx + c = 0 \): \( \alpha + \beta = -\dfrac ba \), \( \alpha\beta = \dfrac ca \).
- The equation with roots α, β is \( x^2 - (\alpha + \beta)x + \alpha\beta = 0 \).
- **Useful identities:** \( \alpha^2 + \beta^2 = (\alpha + \beta)^2 - 2\alpha\beta \); \( (\alpha - \beta)^2 = (\alpha + \beta)^2 - 4\alpha\beta \); \( \alpha^3 + \beta^3 = (\alpha + \beta)^3 - 3\alpha\beta(\alpha + \beta) \).
- **Example:** α, β are the roots of \( 2x^2 - 7x + 4 = 0 \). Find the equation with roots \( \dfrac\alpha\beta \) and \( \dfrac\beta\alpha \).
  - **Given:** \( \alpha + \beta = \tfrac72 \), \( \alpha\beta = 2 \)
  - **Solution:** sum \( = \dfrac{\alpha^2 + \beta^2}{\alpha\beta} = \dfrac{\frac{49}{4} - 4}{2} = \dfrac{33}{8} \); product \( = 1 \)
  - **Answer:** \( x^2 - \dfrac{33}{8}x + 1 = 0 \), i.e. \( 8x^2 - 33x + 8 = 0 \)
- **Example:** roots of \( 3x^2 + 5x + 1 = 0 \): \( 27(\alpha^3 + \beta^3) = 27\left[\left(-\tfrac53\right)^3 - 3\left(\tfrac13\right)\left(-\tfrac53\right)\right] = 27\left(-\tfrac{125}{27} + \tfrac53\right) = -80 \).

## Quadratic inequalities
- Factorise, find the critical values, then use the shape: for \( (x - a)(x - b) < 0 \) with \( a < b \), the answer is **between**: \( a < x < b \); for \( > 0 \) it is **outside**: \( x < a \) or \( x > b \).
- **Example:** Solve \( 2x^2 + x - 6 < 0 \).
  - **Solution:** \( (2x - 3)(x + 2) < 0 \), critical values −2 and \( \tfrac32 \)
  - **Answer:** \( -2 < x < \tfrac32 \)

## Cubic functions and operations on polynomials
- A **cubic** \( ax^3 + bx^2 + cx + d \) has up to three real roots and up to two turning points.
- **Division:** \( f(x) = (\text{divisor})(\text{quotient}) + \text{remainder} \); the remainder has a lower degree than the divisor.
- **Remainder theorem:** the remainder when f(x) is divided by \( (x - a) \) is \( f(a) \); by \( (ax - b) \) it is \( f\left(\tfrac ba\right) \).
- **Factor theorem:** \( (x - a) \) is a factor if and only if \( f(a) = 0 \).
- **Example:** \( f(x) = 2x^3 + px^2 + qx - 5 \) has \( (x - 1) \) as a factor and remainder 27 when divided by \( (x + 2) \). Find p and q.
  - **Solution:** \( f(1) = 2 + p + q - 5 = 0 \Rightarrow p + q = 3 \); \( f(-2) = -16 + 4p - 2q - 5 = 27 \Rightarrow 2p - q = 24 \)
  - **Answer:** \( p = 9 \), \( q = -6 \)
- **Example:** Factorise \( f(x) = 6x^3 + 13x^2 + 2x - 5 \), given \( f(-1) = 0 \).
  - **Solution:** divide by \( (x + 1) \): \( 6x^2 + 7x - 5 = (2x - 1)(3x + 5) \)
  - **Answer:** \( (x + 1)(2x - 1)(3x + 5) \)
- **Divisible by a quadratic:** if \( x^2 + x - 6 = (x + 3)(x - 2) \) divides f(x), then \( f(-3) = 0 \) and \( f(2) = 0 \).
- **Identity method:** compare coefficients. If \( 2x^3 + mx^2 + nx + 11 = (x^2 + 5x + 1)(2x - 5) + 30x + 16 \), expand and compare: \( m = 5 \), \( n = 7 \).

## Past questions, step by step
- WAEC 2009: (x + 3) is a factor of \( x^3 + 3x^2 + nx - 12 \). Find n.
  - **Formula (factor theorem):** \( x - a \) is a factor when f(a) = 0; here a = −3.
  - **Solution:** \( f(-3) = -27 + 27 - 3n - 12 \); \( -3n - 12 = 0 \); \( n = -4 \)
  - **Answer:** n = −4
- WAEC 2016: The remainder when \( x^3 - 2x + m \) is divided by x − 1 equals the remainder when \( 2x^3 + x - m \) is divided by 2x + 1. Find m.
  - **Solution:** first: \( f(1) = 1 - 2 + m = m - 1 \); second, use \( x = -\tfrac12 \): \( 2\left(-\tfrac18\right) - \tfrac12 - m = -\tfrac34 - m \); \( m - 1 = -\tfrac34 - m \); \( 2m = \tfrac14 \Rightarrow m = \tfrac18 \)
  - **Answer:** \( m = \tfrac18 \)
- WAEC 2017: α and β are the roots of \( 2x^2 - 3x + 4 = 0 \). Find \( \dfrac{\alpha}{\beta} + \dfrac{\beta}{\alpha} \).
  - **Formula:** \( \alpha + \beta = -\tfrac{b}{a} \), \( \alpha\beta = \tfrac{c}{a} \), \( \alpha^2 + \beta^2 = (\alpha + \beta)^2 - 2\alpha\beta \)
  - **Solution:** \( \alpha + \beta = \tfrac32 \); \( \alpha\beta = 2 \); \( \alpha^2 + \beta^2 = \tfrac94 - 4 = -\tfrac74 \); \( \dfrac{\alpha^2 + \beta^2}{\alpha\beta} = -\tfrac74 \div 2 = -\tfrac78 \)
  - **Answer:** \( -\tfrac78 \)
- WAEC 2010: The roots of a quadratic are \( 3 - \sqrt3 \) and \( 3 + \sqrt3 \). Find the equation.
  - **Solution:** sum = 6; product \( = 9 - 3 = 6 \); \( x^2 - (\text{sum})x + \text{product} = 0 \)
  - **Answer:** \( x^2 - 6x + 6 = 0 \)

## Common traps
- Divide by \( (x + 2) \) means substitute \( x = -2 \).
- Reverse the inequality sign when dividing by a negative number.
- \( \alpha + \beta = -\dfrac ba \), with the minus sign.
- Real roots need \( b^2 - 4ac \ge 0 \) (equal roots allowed).
- When \( (x + 1)^2 \) is a factor, both \( f(-1) = 0 \) and \( f'(-1) = 0 \).

## Quick revision
- Turning point by completing the square; symmetry \( x = -\tfrac{b}{2a} \).
- Discriminant tells the nature of roots.
- Sum \( -\tfrac ba \), product \( \tfrac ca \).
- Remainder \( f(a) \); factor when \( f(a) = 0 \).
- Quadratic inequality: less than → between; greater than → outside.

=== Easy ways to remember ===
## In one minute
- **Sum of roots −b/a, product c/a.**
- **Remainder = f(a): divide by (x + 2), put x = −2.**
- **Less than: between the roots; greater than: outside.**

=== Step: Quadratics and their roots ===
## Nature of roots 🧠 "b² − 4ac decides"
- Positive: two distinct roots; zero: equal roots; negative: none.
- Complete the square for the least value: \( 3x^2 - 6x + 10 = 3(x - 1)^2 + 7 \), least value 7.
- Sum \( -\tfrac ba \), product \( \tfrac ca \), new equation \( x^2 - (\text{sum})x + \text{product} = 0 \).
- \( \alpha^2 + \beta^2 = (\alpha + \beta)^2 - 2\alpha\beta \).

=== Step: Remainder and factor theorems ===
## Dividing polynomials 🧠 "Put the root of the divisor in"
- Remainder of f(x) ÷ (x − a) is f(a); for (2x − 1) put x = ½.
- Factor when the remainder is 0.
- Two conditions give two equations in p and q.
- After one factor, divide and factorise the quadratic that is left.

=== Step: Inequalities and linear programming ===
## Solving inequalities 🧠 "Less is inside, more is outside"
- \( (2x - 3)(x + 2) < 0 \) gives \( -2 < x < \tfrac32 \).
- A greater-than sign gives the two outside intervals.
- Dividing by a negative number flips the sign.
- Linear programming: test the corners of the feasible region.

## Quick summary
- Linear and quadratic functions, completing the square and the discriminant.
- Sum and product of roots.
- Remainder and factor theorems, cubics and inequalities.

## Quick revision: memory hooks
- 🧠 **"Plug in the opposite":** divisor x − a → f(a); x + 3 → f(−3); 2x + 1 → \( f(-\tfrac12) \).
- 🧠 **"Remainder 0 ⟺ factor."**
- 🧠 **Roots: "minus b over a, c over a"** — sum \( -\tfrac{b}{a} \), product \( \tfrac{c}{a} \).
- 🧠 **Symmetric expressions go back to sum and product:** \( \alpha^2 + \beta^2 = (\alpha + \beta)^2 - 2\alpha\beta \).
- 🧠 **Build an equation: "x² − sum x + product".**
"""
