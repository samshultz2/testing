"""Mathematics notes: number and numeration (bases, fractions and percentages,
indices/logarithms/surds, sets). Maths is written in \\( ... \\) and worked
examples use the Formula / Given / Solution / Answer layout."""

N = {}

N['Number bases / Modular Arithmetic'] = r"""
## What a number base is
- A **base** (radix) is the number of different digits a system uses. **Base 10** (denary) uses 0–9; **base 2** (binary) uses 0 and 1; **base 8** (octal) uses 0–7; base 5 uses 0–4.
- **In base b the digits run from 0 to b − 1.** So "7" cannot appear in base 6 or base 7, and "2" cannot appear in base 2. If a number shows the digit 6, its base must be **at least 7**.
- Each place is a **power of the base**: in \( 3204_5 \) the places are \( 5^3, 5^2, 5^1, 5^0 \) (125, 25, 5, 1).
- The base is written as a small subscript: \( 1011_2 \), \( 245_8 \), \( 43_{10} \).

## Converting any base to base 10
- Multiply each digit by its place value (a power of the base) and add.
- **Formula:** \( (d_n \dots d_2 d_1 d_0)_b = d_n b^n + \dots + d_2 b^2 + d_1 b + d_0 \)
- **Example:** convert \( 3204_5 \) to base 10.
  - **Solution:** \( 3 \times 5^3 + 2 \times 5^2 + 0 \times 5 + 4 = 375 + 50 + 0 + 4 \)
  - **Answer:** \( 429_{10} \)
- **Fractional parts** use negative powers: \( 0.11_2 = 1 \times 2^{-1} + 1 \times 2^{-2} = \tfrac12 + \tfrac14 = 0.75_{10} \).
- **Example:** \( 12.21_3 = 1 \times 3 + 2 + 2 \times \tfrac13 + 1 \times \tfrac19 = 5 + \tfrac{7}{9} = 5\tfrac79 \).

## Converting base 10 to another base
- **Whole numbers: divide repeatedly by the new base and write the remainders from the bottom up.**
- **Example:** convert 43 to base 2.
  - **Solution:** 43 ÷ 2 = 21 r 1; 21 ÷ 2 = 10 r 1; 10 ÷ 2 = 5 r 0; 5 ÷ 2 = 2 r 1; 2 ÷ 2 = 1 r 0; 1 ÷ 2 = 0 r 1.
  - **Answer:** read the remainders upwards: \( 101011_2 \).
- **Fractional parts: multiply repeatedly by the new base and write the whole-number parts from the top down.**
- **Example:** convert 0.375 to base 2.
  - **Solution:** 0.375 × 2 = **0**.75; 0.75 × 2 = **1**.5; 0.5 × 2 = **1**.0.
  - **Answer:** \( 0.011_2 \).
- **From one non-ten base to another** (say base 5 to base 3): **go through base 10** — change to base 10 first, then to the new base.
- **Binary ↔ octal shortcut:** group binary digits in threes from the point (\( 2^3 = 8 \)): \( 101\,011_2 = 53_8 \).

## Operations in other bases
- **Addition:** add column by column as usual; whenever a column total reaches the base, **carry 1 for every complete base** and write what is left.
  - **Example:** \( 3 4_5 + 2 3_5 \): units 4 + 3 = 7 = 1 five + 2 → write 2, carry 1; fives 3 + 2 + 1 = 6 = 1 five + 1 → write 1, carry 1. **Answer:** \( 112_5 \).
- **Subtraction:** when you borrow, you borrow **one base** (5 in base 5, 2 in base 2), not ten.
  - **Example:** \( 102_3 - 21_3 \): units 2 − 1 = 1; threes 0 − 2: borrow 3 → 3 − 2 = 1; the 1 becomes 0. **Answer:** \( 11_3 \). (Check: 11 − 7 = 4 = \( 11_3 \).)
- **Multiplication and division:** the safest exam method is **convert to base 10, work, convert back**.
  - **Example:** \( 12_3 \times 21_3 \): \( 12_3 = 5 \), \( 21_3 = 7 \), 5 × 7 = 35 = \( 1022_3 \).
- **Solving for an unknown base:** write both sides in base 10 and solve.
  - **Example:** if \( 25_x = 17_{10} \), find x. **Solution:** \( 2x + 5 = 17 \Rightarrow x = 6 \). **Answer:** base 6 (check: digit 5 < 6 ✓).
  - **Example:** if \( 132_x = 42_{10} \): \( x^2 + 3x + 2 = 42 \Rightarrow x^2 + 3x - 40 = 0 \Rightarrow (x + 8)(x - 5) = 0 \), so **x = 5** (a base is positive and greater than every digit).

## Modular (clock) arithmetic
- **a mod m** is the **remainder when a is divided by m**. \( 17 \bmod 5 = 2 \); \( 23 \bmod 7 = 2 \); \( 30 \bmod 6 = 0 \).
- \( a \equiv b \pmod m \) ("a is congruent to b modulo m") means **a and b leave the same remainder** on division by m, i.e. **m divides a − b**: \( 26 \equiv 5 \pmod 7 \) because 26 − 5 = 21.
- In mod m the only numbers used are **0, 1, …, m − 1**.
- **Add, subtract or multiply normally, then reduce** (take the remainder): in mod 7, \( 5 + 4 = 9 \equiv 2 \); \( 3 \times 5 = 15 \equiv 1 \); \( 2 - 5 = -3 \equiv 4 \) (add 7 to a negative answer).
- **Negative numbers:** add the modulus until the result is in range: \( -10 \bmod 7 = -10 + 14 = 4 \).
- **Solving congruences:** try each value 0 to m − 1.
  - **Example:** solve \( 3x \equiv 2 \pmod 5 \). **Solution:** x = 0, 1, 2, 3, 4 give 3x = 0, 3, 6 ≡ 1, 9 ≡ 4, 12 ≡ 2. **Answer:** x = 4.
- **Days of the week are mod 7:** if today is Monday, 100 days from now is 100 mod 7 = 2 days after Monday = **Wednesday**.
- **Clock arithmetic:** a 12-hour clock is mod 12: 9 o'clock + 7 hours = 16 mod 12 = **4 o'clock**.
- **Modular tables:** a multiplication table in mod m shows each product reduced; the **identity** is 1 and the **inverse** of a is the number b with \( ab \equiv 1 \).

## Past questions, step by step
- JAMB 2018: Add \( 54_8 \) and \( 67_8 \), giving your answer in base eight.
  - **Method:** add column by column from the right; every 8 you make carries 1.
  - **Solution:** units: \( 4 + 7 = 11 = 1 \times 8 + 3 \) → write 3, carry 1; eights: \( 5 + 6 + 1 = 12 = 1 \times 8 + 4 \) → write 4, carry 1; write the last carry 1
  - **Answer:** \( 143_8 \)
  - **Check:** \( 54_8 = 44 \), \( 67_8 = 55 \), \( 44 + 55 = 99 \), and \( 143_8 = 64 + 32 + 3 = 99 \).
- JAMB 2011: If \( 2q3_5 = 77_8 \), find q.
  - **Method:** change both sides to base ten, then solve.
  - **Solution:** \( 77_8 = 7 \times 8 + 7 = 63 \); \( 2q3_5 = 2 \times 25 + 5q + 3 = 53 + 5q \); \( 53 + 5q = 63 \Rightarrow 5q = 10 \Rightarrow q = 2 \)
  - **Answer:** q = 2
- JAMB 1996: Convert \( 2232_4 \) to base six.
  - **Method:** base 4 → base 10 (multiply by place values), then base 10 → base 6 (divide by 6, read the remainders upwards).
  - **Solution:** \( 2 \times 64 + 2 \times 16 + 3 \times 4 + 2 = 128 + 32 + 12 + 2 = 174 \); \( 174 \div 6 = 29 \) r 0; \( 29 \div 6 = 4 \) r 5; \( 4 \div 6 = 0 \) r 4
  - **Answer:** \( 450_6 \)
- JAMB 2026: Convert \( 111.101_2 \) to base 10.
  - **Solution:** whole part \( 4 + 2 + 1 = 7 \); after the point the place values are \( \tfrac12, \tfrac14, \tfrac18 \): \( \tfrac12 + 0 + \tfrac18 = \tfrac58 \)
  - **Answer:** \( 7\tfrac58 \)

## Common traps
- **Remainders are read from the bottom up** for whole numbers; **whole parts are read from the top down** for fractions.
- **The base must be bigger than every digit** in the number; reject a solution that is too small or negative.
- When borrowing in base b, you borrow **b**, not 10.
- Don't multiply in base 5 "in your head" — convert to base 10 first.
- \( a \bmod m \) is never negative and never equal to m.

## Quick revision
- Place values are powers of the base; digits go from 0 to b − 1.
- To base 10: multiply by powers and add. From base 10: divide and read remainders up; for fractions multiply and read whole parts down.
- Two non-ten bases: go through base 10.
- Carry or borrow one base.
- Modular arithmetic works with remainders; reduce after each operation.

=== Easy ways to remember ===
## In one minute
- **Digits stop one short of the base.**
- **Up by multiplying, down by dividing:** to base 10 multiply by powers; from base 10 divide and read remainders up.
- **Mod = remainder.**

=== Step: Place values and conversion to base 10 ===
## Place values 🧠 "Powers from the right, starting at zero"
- In base b the places from the right are \( b^0, b^1, b^2, b^3 \dots \) (1, b, b², b³).
- \( 3204_5 = 3(125) + 2(25) + 0(5) + 4 = 429 \).
- After the point: \( b^{-1}, b^{-2} \dots \); \( 0.11_2 = \tfrac12 + \tfrac14 = 0.75 \).
- **Digits run from 0 to b − 1**, so a number containing 6 is in base 7 or more.
- Unknown base: write in base 10, solve, and **keep only the answer bigger than every digit**.

=== Step: From base 10 to another base ===
## Divide down, read up 🧠 "Remainders climb the ladder"
- Divide by the new base again and again; **write the remainders and read them from the bottom up**: \( 43 = 101011_2 \).
- Fractions: **multiply** by the base and collect the whole-number parts **from the top down**: \( 0.375 = 0.011_2 \).
- Base 5 to base 3: **through base 10**.
- Binary to octal: group in threes; binary to base 16: group in fours.

=== Step: Adding and subtracting in a base ===
## Carry a base, borrow a base 🧠 "In base 5, five makes one"
- Add normally; each time a column reaches the base, **carry 1 and write the excess**: \( 34_5 + 23_5 = 112_5 \).
- Borrowing gives **one whole base**: in base 3 you borrow 3.
- Multiplying or dividing: **convert to base 10, work, convert back**.
- Check any answer by changing everything to base 10.

=== Step: Modular arithmetic ===
## Clock maths 🧠 "Mod means what's left over"
- \( 17 \bmod 5 = 2 \); in mod m only 0 to m − 1 exist.
- Work normally, then take the remainder; for a negative, **add m** until it's positive.
- \( a \equiv b \pmod m \) when m divides a − b.
- **Days are mod 7, hours mod 12**: 100 days after Monday is Wednesday.
- Solve \( 3x \equiv 2 \pmod 5 \) by trying 0–4: x = 4.

## Quick summary
- Place values and base 10.
- Divide-and-read-up conversions.
- Carrying and borrowing a whole base.
- Remainders in modular arithmetic.

## Quick revision: memory hooks
- 🧠 **"Up by multiplying, down by dividing":** to base 10 you **multiply** by powers of the base; from base 10 you **divide** by the base.
- 🧠 **"Remainders read from the roof":** after repeated division, read the remainders from the **bottom up**.
- 🧠 **"No digit reaches the base":** base 5 uses only 0–4; a 5 in a base-5 number means the question (or your working) is wrong. The **smallest possible base is one more than the biggest digit**.
- 🧠 **Place values are the base's powers:** base 2 → 1, 2, 4, 8, 16, 32…; base 8 → 1, 8, 64, 512. After the point: \( \tfrac12, \tfrac14, \tfrac18 \) in base 2.
- 🧠 **Binary ↔ octal by threes:** group binary digits in **threes** from the point (101 110 → 56₈).
- 🧠 **Clock arithmetic:** "mod n" keeps only the **remainder** after dividing by n; a negative answer gets n added until it is between 0 and n − 1.
"""

N['Fractions, Decimals, Approximations and Percentages'] = r"""
## Fractions and decimals
- A **proper fraction** has numerator < denominator (\( \tfrac34 \)); an **improper fraction** has numerator ≥ denominator (\( \tfrac74 \)); a **mixed number** is a whole number and a fraction (\( 1\tfrac34 \)).
- **Add or subtract:** use the **LCM of the denominators**: \( \tfrac23 + \tfrac14 = \tfrac{8}{12} + \tfrac{3}{12} = \tfrac{11}{12} \).
- **Multiply:** top × top, bottom × bottom (cancel first): \( \tfrac23 \times \tfrac{9}{10} = \tfrac{3}{5} \).
- **Divide:** multiply by the **reciprocal** of the second fraction: \( \tfrac34 \div \tfrac{9}{8} = \tfrac34 \times \tfrac89 = \tfrac23 \).
- **Order of operations — BODMAS:** Brackets, Of, Division, Multiplication, Addition, Subtraction. "Of" means multiply: \( \tfrac23 \) of 12 = 8.
- **Fraction → decimal:** divide the top by the bottom: \( \tfrac38 = 0.375 \). **Recurring:** \( \tfrac13 = 0.\dot3 \), \( \tfrac{2}{11} = 0.\dot1\dot8 \).
- **Recurring decimal → fraction:** \( 0.\dot{4} = \tfrac49 \); \( 0.\dot2\dot7 = \tfrac{27}{99} = \tfrac{3}{11} \); \( 0.1\dot6 \): let x = 0.1666…, 10x = 1.666…, 100x = 16.666…, so 90x = 15, \( x = \tfrac16 \).
- **Comparing fractions:** change to decimals or to a common denominator; \( \tfrac58 = 0.625 > \tfrac35 = 0.6 \).

## Significant figures and decimal places
- **Decimal places (d.p.)** count digits **after the decimal point**. 3.14159 to 2 d.p. = **3.14**; to 3 d.p. = **3.142**.
- **Significant figures (s.f.)** count from the **first non-zero digit**:
  - Leading zeros are **not** significant: 0.00452 has 3 s.f.
  - Zeros **between** non-zero digits are significant: 4005 has 4 s.f.
  - Trailing zeros after a decimal point **are** significant: 2.50 has 3 s.f.
- **Rounding rule:** look at the next digit; **5 or more rounds up**, less than 5 leaves it.
- **Examples:** 0.004 637 to 2 s.f. = **0.0046**; 48 650 to 3 s.f. = **48 700**; 7.0596 to 3 s.f. = **7.06**; 2.995 to 2 d.p. = **3.00**.
- Rounding a whole number to s.f. keeps its size with **zeros as placeholders**: 3 762 to 1 s.f. = 4 000 (not 4).

## Approximation and percentage error
- **Error = |measured (approximate) value − actual value|.**
- **Formula:** \( \text{Percentage error} = \dfrac{\text{error}}{\text{actual value}} \times 100\% \)
- **Example:** a length of 2.4 m is measured as 2.5 m. Find the percentage error.
  - **Given:** actual = 2.4 m; measured = 2.5 m; error = 0.1 m.
  - **Solution:** \( \dfrac{0.1}{2.4} \times 100 = 4.17\% \)
  - **Answer:** 4.17%
- **Maximum possible error** of a measurement is **half the unit** it was measured to: "35 cm to the nearest cm" lies between 34.5 and 35.5 cm (error 0.5 cm), so the percentage error is \( \dfrac{0.5}{35} \times 100 \approx 1.43\% \).

## Percentages
- **Percent means "out of 100"**: \( 15\% = \tfrac{15}{100} = 0.15 \).
- **x as a percentage of y:** \( \dfrac{x}{y} \times 100\% \).
- **Percentage increase or decrease:** \( \dfrac{\text{change}}{\text{original}} \times 100\% \).
- **Increase N by r%:** multiply by \( \left(1 + \tfrac{r}{100}\right) \); **decrease by r%:** multiply by \( \left(1 - \tfrac{r}{100}\right) \).
- **Finding the original after a change (reverse percentage):** if a price **after a 20% increase** is ₦3 600, the original is \( 3600 \div 1.2 = ₦3\,000 \) (not 3 600 − 20%).

## Simple interest
- **Formula:** \( I = \dfrac{PRT}{100} \), and the **amount** \( A = P + I \)
- **Where:** P = principal (money invested or borrowed); R = rate per cent **per annum**; T = time **in years**; I = interest.
- **Example:** find the simple interest on ₦5 000 at 8% per annum for 3 years.
  - **Given:** P = 5 000; R = 8; T = 3.
  - **Solution:** \( I = \dfrac{5000 \times 8 \times 3}{100} = 1200 \)
  - **Answer:** ₦1 200 (amount ₦6 200).
- **Rearranged:** \( P = \dfrac{100I}{RT} \), \( R = \dfrac{100I}{PT} \), \( T = \dfrac{100I}{PR} \).
- **Months to years:** 9 months = \( \tfrac{9}{12} = \tfrac34 \) year; days: divide by 365.
- **Compound interest (for comparison):** \( A = P\left(1 + \tfrac{R}{100}\right)^n \); interest = A − P.

## Profit and loss
- **Profit = selling price (SP) − cost price (CP)**; a **loss** when SP < CP.
- **Formula:** \( \text{Profit \%} = \dfrac{\text{profit}}{\text{CP}} \times 100\% \); \( \text{Loss \%} = \dfrac{\text{loss}}{\text{CP}} \times 100\% \) — **always on the cost price**.
- **Example:** a trader buys a radio for ₦8 000 and sells it for ₦9 200. Find the profit per cent.
  - **Solution:** profit = 1 200; \( \dfrac{1200}{8000} \times 100 = 15\% \)
  - **Answer:** 15% profit.
- **SP for a given profit:** \( SP = CP \times \dfrac{100 + \text{profit\%}}{100} \); **CP from SP:** \( CP = \dfrac{100 \times SP}{100 + \text{profit\%}} \).
- **Discount** is taken off the **marked price**: a 10% discount on ₦2 000 gives ₦1 800.
- **Commission** is a percentage of sales paid to an agent.

## Ratio, proportion and rate
- A **ratio** compares quantities of the same kind in the same units: 40 cm : 2 m = 40 : 200 = **1 : 5**.
- **Sharing in a ratio:** add the parts. Share ₦600 in the ratio 2 : 3 → total parts 5; shares \( \tfrac25 \times 600 = 240 \) and \( \tfrac35 \times 600 = 360 \).
- **Direct proportion:** more of one gives more of the other (cost of items). **Inverse proportion:** more of one gives less of the other (more workers, fewer days): 6 men take 10 days → 15 men take \( \dfrac{6 \times 10}{15} = 4 \) days.
- **Rate** compares different quantities: speed (km/h), price per kg, work per hour. **Speed = distance ÷ time.**
- **Combining ratios:** if a : b = 2 : 3 and b : c = 4 : 5, make b the same: a : b : c = 8 : 12 : 15.
- **Foreign exchange:** if 1 US dollar = ₦1 500, then ₦45 000 = \( 45000 \div 1500 = 30 \) dollars.

## Shares and value added tax (VAT)
- A company's **capital** is divided into **shares**; the **nominal (face/par) value** is the printed value; the **market value** is what a share sells for today.
- **Dividend** = the profit paid per share, usually a **percentage of the nominal value**.
- **Example:** a man buys 2 000 ₦1 shares at ₦1.50 each and a 12% dividend is declared. Find his income and his yield.
  - **Solution:** cost = 2 000 × 1.50 = ₦3 000; dividend = 12% of nominal ₦2 000 = ₦240; yield = \( \dfrac{240}{3000} \times 100 = 8\% \)
  - **Answer:** income ₦240; yield 8%.
- **Yield (return)** \( = \dfrac{\text{dividend received}}{\text{amount invested}} \times 100\% \).
- **VAT (value added tax)** is a tax added to the price of goods and services: **price with VAT = price × (1 + VAT rate)**. With 7.5% VAT, an item of ₦4 000 costs \( 4000 \times 1.075 = ₦4\,300 \).
- **Removing VAT:** price before VAT = price with VAT ÷ 1.075.

## Past questions, step by step
- JAMB 2020: Find the simple interest rate per annum at which N1000 amounts to N1240 in 3 years.
  - **Formula:** \( I = \dfrac{PRT}{100} \Rightarrow R = \dfrac{100I}{PT} \)
  - **Given:** P = N1000, A = N1240, T = 3 years
  - **Solution:** \( I = 1240 - 1000 = 240 \); \( R = \dfrac{100 \times 240}{1000 \times 3} = \dfrac{24000}{3000} = 8 \)
  - **Answer:** 8%
- JAMB 1985: Money invested at 8% simple interest amounts to N330 after 4 years. Find the amount invested.
  - **Formula:** \( A = P\left(1 + \dfrac{RT}{100}\right) \)
  - **Solution:** \( 1 + \dfrac{8 \times 4}{100} = 1.32 \); \( P = \dfrac{330}{1.32} = 250 \)
  - **Answer:** N250
  - **Watch out:** N330 is the **amount** (principal + interest), not the interest.
- JAMB 2022: A dress is sold for N3800 at a 20% discount. What was its original price?
  - **Method:** after a 20% discount the buyer pays 80% of the price.
  - **Solution:** \( 0.8 \times \text{price} = 3800 \); \( \text{price} = \dfrac{3800}{0.8} = 4750 \)
  - **Answer:** N4750
  - **Watch out:** adding 20% of N3800 (N4560) is wrong: the 20% was taken from the **original** price.
- JAMB 2018: Write 0.04945 to two significant figures.
  - **Solution:** the first significant figure is the 4 (leading zeros don't count); keep 4 and 9; the next digit is 4, less than 5, so round down
  - **Answer:** 0.049

## Common traps
- **Profit or loss per cent is always on the cost price**, not the selling price.
- **Reverse percentage: divide**, don't subtract the percentage of the new value.
- In \( I = \tfrac{PRT}{100} \), **T is in years** (convert months).
- 0.00452 has **3** s.f. (leading zeros don't count); 4005 has **4**.
- **Dividend is on the nominal value**; yield is on the money actually spent.
- BODMAS: "of" before division.

## Quick revision
- Fractions: LCM to add; reciprocal to divide; recurring decimals to fractions.
- Decimal places vs significant figures; rounding.
- Percentage error = error ÷ actual × 100.
- Percentage change; reverse percentages.
- Simple interest PRT/100; profit/loss on CP; discount on marked price.
- Ratio sharing, direct and inverse proportion, rates.
- Shares: nominal value, market value, dividend, yield; VAT.

=== Easy ways to remember ===
## In one minute
- **Percent of the ORIGINAL** (change ÷ original; profit ÷ cost).
- **I = PRT/100 with T in years.**
- **Decimal places count after the point; significant figures count from the first non-zero digit.**

=== Step: Fractions and decimals ===
## Fractions 🧠 "Add with LCM, divide by flipping"
- Add or subtract: common denominator (LCM). Multiply: across. Divide: **multiply by the reciprocal**.
- **BODMAS**: brackets, of, division, multiplication, addition, subtraction.
- \( 0.\dot4 = \tfrac49 \), \( 0.\dot2\dot7 = \tfrac{27}{99} = \tfrac{3}{11} \): repeating digits over that many 9s.
- Compare fractions by turning them into decimals.

=== Step: Rounding and errors ===
## d.p. vs s.f. 🧠 "Places after the point; figures after the first real digit"
- 3.14159 → 3.14 (2 d.p.); 0.004637 → 0.0046 (2 s.f.); 48 650 → 48 700 (3 s.f.).
- Zeros **between** digits count; **leading** zeros don't.
- \( \text{Percentage error} = \dfrac{\text{error}}{\text{actual}} \times 100\% \).
- "To the nearest cm" → maximum error 0.5 cm.

=== Step: Percentages, interest, profit and loss ===
## Money maths 🧠 "Always on the original (cost)"
- Change % = change ÷ original × 100; reverse % = divide by \( 1 \pm \tfrac{r}{100} \).
- \( I = \dfrac{PRT}{100} \); A = P + I; months ÷ 12.
- Profit % and loss % on **cost price**; discount on **marked price**.
- SP = CP × (100 + profit%) ÷ 100.

=== Step: Ratio, rate, shares and VAT ===
## Ratios and shares 🧠 "Add the parts, then share"
- Share ₦600 in 2 : 3 → 240 and 360.
- Inverse proportion: men × days stays constant.
- Dividend is a % of **nominal** value; **yield = dividend ÷ money spent × 100**.
- Price with VAT = price × (1 + rate); 7.5% VAT → × 1.075.

## Quick summary
- Fraction rules and recurring decimals.
- Decimal places, significant figures, percentage error.
- Percentages, simple interest, profit and loss.
- Ratio, proportion, rate, shares, VAT.

## Quick revision: memory hooks
- 🧠 **"PRT over a hundred":** \( I = \dfrac{PRT}{100} \); **Amount = Principal + Interest**.
- 🧠 **"Percent = per hundred":** turn every % into a **multiplier**: up 20% → × 1.2, down 20% → × 0.8, VAT 7.5% → × 1.075.
- 🧠 **Reverse percentage: divide by the multiplier**, never take the % of the new price.
- 🧠 **Compound interest grows on itself:** \( A = P\left(1 + \tfrac{r}{100}\right)^n \); depreciation uses \( \left(1 - \tfrac{r}{100}\right)^n \).
- 🧠 **"Zeros in front never count":** in 0.00305, significant figures start at 3; zeros **between** non-zero digits always count.
- 🧠 **BODMAS for fractions:** "of" means multiply, and it comes before ÷: \( 2 \div \tfrac14 \text{ of } 28 = 2 \div 7 \).
- 🧠 **Percentage error** = \( \dfrac{\text{error}}{\text{true value}} \times 100 \) (true value at the bottom).
"""

N['Indices, Logarithms and Surds'] = r"""
## Laws of indices
- In \( a^n \), a is the **base** and n the **index** (power or exponent).
- **The laws:**
  - \( a^m \times a^n = a^{m+n} \) (multiply → **add** the powers)
  - \( a^m \div a^n = a^{m-n} \) (divide → **subtract**)
  - \( (a^m)^n = a^{mn} \) (power of a power → **multiply**)
  - \( (ab)^n = a^n b^n \) and \( \left(\dfrac{a}{b}\right)^n = \dfrac{a^n}{b^n} \)
  - \( a^0 = 1 \) (any non-zero base)
  - \( a^{-n} = \dfrac{1}{a^n} \) (a negative index means **reciprocal**)
  - \( a^{\frac1n} = \sqrt[n]{a} \) and \( a^{\frac{m}{n}} = \left(\sqrt[n]{a}\right)^m \) (**root first, then power**)
- **Example:** simplify \( 27^{\frac23} \). **Solution:** \( \left(\sqrt[3]{27}\right)^2 = 3^2 \). **Answer:** 9.
- **Example:** evaluate \( \left(\dfrac{16}{81}\right)^{-\frac34} \). **Solution:** flip for the negative: \( \left(\dfrac{81}{16}\right)^{\frac34} = \left(\dfrac{3}{2}\right)^3 \). **Answer:** \( \dfrac{27}{8} \).
- **Example:** simplify \( \dfrac{2^{n+2} - 2^{n}}{2^{n+1}} \). **Solution:** factor \( 2^n \): \( \dfrac{2^n(4 - 1)}{2^n \times 2} = \dfrac32 \).

## Equations involving indices
- **Make the bases the same, then equate the powers.**
- **Example:** solve \( 8^{x} = 32 \).
  - **Solution:** \( 2^{3x} = 2^5 \Rightarrow 3x = 5 \)
  - **Answer:** \( x = \tfrac53 \)
- **Example:** solve \( 9^{x+1} = 27^{x} \). **Solution:** \( 3^{2x+2} = 3^{3x} \Rightarrow 2x + 2 = 3x \). **Answer:** x = 2.
- **Quadratic type:** \( 2^{2x} - 6(2^x) + 8 = 0 \): let \( y = 2^x \): \( y^2 - 6y + 8 = 0 \Rightarrow y = 2 \) or 4, so \( 2^x = 2 \Rightarrow x = 1 \) or \( 2^x = 4 \Rightarrow x = 2 \).
- **When the bases can't be matched, take logarithms of both sides:** \( 3^x = 20 \Rightarrow x = \dfrac{\log 20}{\log 3} \approx 2.73 \).

## Standard form
- **Standard form (scientific notation):** \( A \times 10^n \) where \( 1 \le A < 10 \) and n is an integer.
- Large numbers: 345 000 = \( 3.45 \times 10^5 \); small numbers: 0.000 72 = \( 7.2 \times 10^{-4} \).
- **Multiplying:** multiply the A's and add the powers: \( (3 \times 10^4)(5 \times 10^{-2}) = 15 \times 10^2 = 1.5 \times 10^3 \).
- **Dividing:** divide the A's and subtract the powers.
- **Adding:** first write both with the **same power** of 10.

## Logarithms
- **Definition:** \( \log_a x = n \iff a^n = x \). A logarithm **is a power**: \( \log_2 8 = 3 \) because \( 2^3 = 8 \); \( \log_{10} 1000 = 3 \); \( \log_5 \tfrac{1}{25} = -2 \).
- **Laws of logarithms:**
  - \( \log_a (xy) = \log_a x + \log_a y \)
  - \( \log_a \left(\dfrac{x}{y}\right) = \log_a x - \log_a y \)
  - \( \log_a x^n = n \log_a x \)
  - \( \log_a a = 1 \); \( \log_a 1 = 0 \); \( \log_a a^n = n \); \( a^{\log_a x} = x \)
- **Note:** \( \log(x + y) \ne \log x + \log y \), and \( \dfrac{\log x}{\log y} \ne \log x - \log y \).
- **Example:** simplify \( \log_{10} 25 + \log_{10} 4 \). **Solution:** \( \log_{10}(25 \times 4) = \log_{10} 100 \). **Answer:** 2.
- **Example:** evaluate \( \dfrac{\log 8}{\log 2} \). **Solution:** \( \dfrac{3 \log 2}{\log 2} \). **Answer:** 3.
- **Example:** if \( \log_{10} 2 = 0.3010 \), find \( \log_{10} 50 \). **Solution:** \( \log 50 = \log \tfrac{100}{2} = 2 - 0.3010 \). **Answer:** 1.6990.
- **Example:** solve \( \log_2 (x + 3) + \log_2 (x - 3) = 4 \). **Solution:** \( \log_2 (x^2 - 9) = 4 \Rightarrow x^2 - 9 = 16 \Rightarrow x = \pm 5 \); reject −5 (log of a negative is undefined). **Answer:** x = 5.

## Logarithm to any base and change of base
- **Change of base formula:** \( \log_a x = \dfrac{\log_b x}{\log_b a} \) — usually b = 10 for calculators.
- Special case: \( \log_a b = \dfrac{1}{\log_b a} \).
- **Example:** \( \log_4 32 = \dfrac{\log_2 32}{\log_2 4} = \dfrac52 \).
- **Example:** given \( \log_3 x = 2 \), \( x = 3^2 = 9 \).
- **Common logarithms** are to base 10 (written log); **natural logarithms** are to base e ≈ 2.718 (written ln).

## Relationship between indices and logarithms (and using tables)
- Indices and logs are **inverse operations**: \( 10^{2.5} = x \iff \log_{10} x = 2.5 \).
- In log tables, \( \log_{10} x \) = **characteristic** (whole part, from the position of the decimal point) + **mantissa** (decimal part, from the tables). For 345, characteristic 2 (between \( 10^2 \) and \( 10^3 \)): log 345 = 2.5378. For 0.0345 the characteristic is \( \bar{2} \) ("bar 2", i.e. −2): \( \bar2.5378 \).
- **Antilogarithm** reverses: antilog 2.5378 = 345.
- **Multiply with logs:** add the logs; **divide:** subtract; **powers:** multiply the log by the power; **roots:** divide the log by the root.

## Surds
- A **surd** is an irrational root that cannot be simplified to a whole number or fraction: \( \sqrt2, \sqrt3, \sqrt[3]{5} \). (\( \sqrt9 = 3 \) is **not** a surd.)
- **Rules:** \( \sqrt{ab} = \sqrt a \sqrt b \); \( \sqrt{\dfrac ab} = \dfrac{\sqrt a}{\sqrt b} \); \( \sqrt a \times \sqrt a = a \).
- **Simplify by taking out the largest perfect square:** \( \sqrt{72} = \sqrt{36 \times 2} = 6\sqrt2 \); \( \sqrt{48} = 4\sqrt3 \).
- **Add or subtract only like surds:** \( 3\sqrt2 + 5\sqrt2 = 8\sqrt2 \); \( \sqrt{50} - \sqrt{18} = 5\sqrt2 - 3\sqrt2 = 2\sqrt2 \). \( \sqrt2 + \sqrt3 \) can't be combined.
- **Multiply brackets** like algebra: \( (2 + \sqrt3)(2 - \sqrt3) = 4 - 3 = 1 \).
- **Conjugates:** \( a + \sqrt b \) and \( a - \sqrt b \); their product \( a^2 - b \) is rational.
- **Rationalising the denominator:** multiply top and bottom by the surd (or by the conjugate).
  - \( \dfrac{6}{\sqrt3} = \dfrac{6\sqrt3}{3} = 2\sqrt3 \)
  - **Example:** rationalise \( \dfrac{1}{\sqrt5 - \sqrt3} \). **Solution:** multiply by \( \dfrac{\sqrt5 + \sqrt3}{\sqrt5 + \sqrt3} \): \( \dfrac{\sqrt5 + \sqrt3}{5 - 3} \). **Answer:** \( \dfrac{\sqrt5 + \sqrt3}{2} \).
- **Equality of surds:** if \( a + b\sqrt3 = 4 + 5\sqrt3 \) (a, b rational) then a = 4 and b = 5.

## Past questions, step by step
- JAMB 1996: Calculate \( \log_9 \left(3^{-4} \times 9^2 \times 81^{-1}\right) \).
  - **Method:** write everything as a power of 3, then change to base 9.
  - **Solution:** \( 9^2 = 3^4 \) and \( 81^{-1} = 3^{-4} \); \( 3^{-4} \times 3^4 \times 3^{-4} = 3^{-4} \); \( 3^{-4} = 9^{-2} \); \( \log_9 9^{-2} = -2 \)
  - **Answer:** −2
- JAMB 1989: Solve \( 9^y - 4 \times 3^y + 3 = 0 \).
  - **Method:** \( 9^y = (3^y)^2 \), so let \( p = 3^y \): the equation becomes a quadratic.
  - **Solution:** \( p^2 - 4p + 3 = 0 \); \( (p - 1)(p - 3) = 0 \); \( p = 1 \) or \( p = 3 \); \( 3^y = 1 \Rightarrow y = 0 \); \( 3^y = 3 \Rightarrow y = 1 \)
  - **Answer:** y = 0 or 1
- JAMB 1989: Find p in terms of q if \( \log_3 p + 3\log_3 q = 3 \).
  - **Solution:** \( 3\log_3 q = \log_3 q^3 \); \( \log_3 (pq^3) = 3 \); \( pq^3 = 3^3 = 27 \); \( p = \dfrac{27}{q^3} = \left(\dfrac{3}{q}\right)^3 \)
  - **Answer:** \( p = \left(\dfrac{3}{q}\right)^3 \)
- JAMB 2016: Simplify \( \dfrac{0.026 \times 0.36}{0.69} \) in standard form.
  - **Solution:** \( 0.026 \times 0.36 = 0.00936 \); \( 0.00936 \div 0.69 = 0.013565\ldots \); \( 0.0136 = 1.36 \times 10^{-2} \)
  - **Answer:** \( 1.36 \times 10^{-2} \)

## Common traps
- \( a^m \times a^n \) adds powers — it does **not** multiply them. \( 2^3 \times 3^2 \) can't be combined (different bases).
- \( a^0 = 1 \), not 0. \( a^{-2} = \tfrac{1}{a^2} \), not \( -a^2 \).
- **Fractional index: root first** to keep numbers small.
- \( \log(x + y) \ne \log x + \log y \); \( \log x \div \log y \ne \log(x \div y) \).
- **Reject solutions that make a logarithm's argument zero or negative.**
- Only **like surds** add; \( \sqrt{a + b} \ne \sqrt a + \sqrt b \).

## Quick revision
- Laws of indices including zero, negative and fractional indices.
- Index equations: same base, equate powers; substitution for quadratic types.
- Standard form \( A \times 10^n \), \( 1 \le A < 10 \).
- Log definition and laws; change of base; characteristic and mantissa.
- Surds: simplify, add like surds, rationalise with the conjugate.

=== Easy ways to remember ===
## In one minute
- **Multiply–add, divide–subtract, power–multiply.**
- **A log is a power:** \( \log_a x = n \iff a^n = x \).
- **Rationalise with the conjugate:** \( (\sqrt a - \sqrt b)(\sqrt a + \sqrt b) = a - b \).

=== Step: Laws of indices ===
## Index laws 🧠 "MAD-SPM: Multiply Add, Divide Subtract, Power Multiply"
- \( a^m a^n = a^{m+n} \); \( a^m \div a^n = a^{m-n} \); \( (a^m)^n = a^{mn} \).
- \( a^0 = 1 \); \( a^{-n} = \tfrac{1}{a^n} \) ("negative flips").
- \( a^{\frac mn} = (\sqrt[n]{a})^m \): **bottom is the root, top is the power**: \( 27^{\frac23} = 9 \).
- Equations: **same base, equate powers**: \( 8^x = 32 \Rightarrow 3x = 5 \).
- Standard form \( A \times 10^n \) with \( 1 \le A < 10 \).

=== Step: Logarithms ===
## Log laws 🧠 "Times becomes plus, divide becomes minus, power comes to the front"
- \( \log(xy) = \log x + \log y \); \( \log\tfrac xy = \log x - \log y \); \( \log x^n = n\log x \).
- \( \log_a a = 1 \), \( \log_a 1 = 0 \).
- Change of base: \( \log_a x = \dfrac{\log x}{\log a} \).
- \( \log 25 + \log 4 = \log 100 = 2 \).
- Reject answers that put a negative number inside a log.

=== Step: Surds ===
## Surds 🧠 "Pull out the biggest square"
- \( \sqrt{72} = 6\sqrt2 \); \( \sqrt{48} = 4\sqrt3 \); only **like surds** add.
- \( \sqrt a \times \sqrt a = a \); \( (2 + \sqrt3)(2 - \sqrt3) = 1 \).
- **Rationalise**: multiply top and bottom by the **conjugate** (change the sign in the middle).
- \( \dfrac{1}{\sqrt5 - \sqrt3} = \dfrac{\sqrt5 + \sqrt3}{2} \).

## Quick summary
- Index laws and index equations.
- Standard form.
- Log laws, change of base, log tables.
- Surds: simplifying and rationalising.

## Quick revision: memory hooks
- 🧠 **"Multiply → add, divide → subtract, power of a power → multiply":** \( a^m \times a^n = a^{m+n} \), \( a^m \div a^n = a^{m-n} \), \( (a^m)^n = a^{mn} \).
- 🧠 **"Root first, power next":** \( 8^{2/3} = (\sqrt[3]{8})^2 = 4 \). The **bottom** of the fraction is the root.
- 🧠 **"Negative index = flip it":** \( a^{-n} = \dfrac{1}{a^n} \); anything (not 0) to the power 0 is 1.
- 🧠 **A log is an index:** \( \log_a b = c \iff a^c = b \). "The log asks: **what power?**"
- 🧠 **Log laws copy the index laws:** log of a product = sum of logs; quotient = difference; \( \log a^n = n \log a \); \( \log_a a = 1 \), \( \log 1 = 0 \).
- 🧠 **Same base trick:** write both sides as powers of the **same base**, then equate the indices.
- 🧠 **Surds: "conjugate kills the root":** multiply by \( a - \sqrt b \) to clear \( a + \sqrt b \) from the bottom, because \( (a + \sqrt b)(a - \sqrt b) = a^2 - b \).
"""

N['Sets'] = r"""
## What a set is
- A **set** is a well-defined collection of distinct objects called **elements** (members). Sets are named with capital letters and listed in braces: \( A = \{2, 4, 6, 8\} \).
- \( x \in A \) means "x is an element of A"; \( x \notin A \) means it is not.
- **Ways of describing a set:** listing (\( \{1, 2, 3\} \)), in words ("the first three counting numbers") or **set-builder notation**: \( \{x : x \text{ is an even number}, 0 < x < 10\} = \{2, 4, 6, 8\} \).
- **Cardinality** n(A) is the number of elements: n({a, b, c}) = 3. Repeated elements count once.

## Types of sets
- **Finite set:** has a countable number of elements (days of the week). **Infinite set:** endless (\( \{1, 2, 3, \dots\} \)).
- **Empty (null) set** \( \varnothing \) or { }: no elements, e.g. {x : x is a month with 32 days}. Note \( \{0\} \) and \( \{\varnothing\} \) are **not** empty — each has one element.
- **Universal set** \( U \) (or ξ): the set of all elements under consideration.
- **Subset:** \( A \subseteq B \) if every element of A is in B. **Proper subset** \( A \subset B \) if also A ≠ B. The empty set is a subset of every set, and every set is a subset of itself.
- **Number of subsets** of a set with n elements is \( 2^n \); **number of proper subsets** is \( 2^n - 1 \). {a, b, c} has 8 subsets: ∅, {a}, {b}, {c}, {a,b}, {a,c}, {b,c}, {a,b,c}.
- **Power set** P(A): the set of all subsets of A; \( n(P(A)) = 2^{n(A)} \).
- **Equal sets** have exactly the same elements (order doesn't matter): {1, 2, 3} = {3, 1, 2}. **Equivalent sets** have the same number of elements.
- **Disjoint sets** have no element in common: \( A \cap B = \varnothing \).

## Algebra of sets (operations)
- **Union** \( A \cup B \): elements in A **or** B or both. {1, 2, 3} ∪ {3, 4} = {1, 2, 3, 4}.
- **Intersection** \( A \cap B \): elements in **both** A and B. {1, 2, 3} ∩ {3, 4} = {3}.
- **Complement** \( A' \) (or \( A^c \)): elements of U **not in A**. \( n(A') = n(U) - n(A) \).
- **Difference** \( A - B \) (or \( A \setminus B \)): elements in A but not in B: \( A - B = A \cap B' \).
- **Laws:**
  - Commutative: \( A \cup B = B \cup A \); \( A \cap B = B \cap A \).
  - Associative: \( (A \cup B) \cup C = A \cup (B \cup C) \); same for ∩.
  - Distributive: \( A \cap (B \cup C) = (A \cap B) \cup (A \cap C) \); \( A \cup (B \cap C) = (A \cup B) \cap (A \cup C) \).
  - **De Morgan's laws:** \( (A \cup B)' = A' \cap B' \) and \( (A \cap B)' = A' \cup B' \).
  - Identities: \( A \cup \varnothing = A \); \( A \cap \varnothing = \varnothing \); \( A \cup A' = U \); \( A \cap A' = \varnothing \); \( (A')' = A \); \( A \cup U = U \); \( A \cap U = A \).
  - If \( A \subseteq B \) then \( A \cup B = B \) and \( A \cap B = A \).

## Venn diagrams
- A **rectangle** shows the universal set; **circles** show the sets. The overlap is the intersection.
- **Two sets:** \( n(A \cup B) = n(A) + n(B) - n(A \cap B) \).
- **Example:** in a class of 40, 25 study French, 20 study Hausa and 8 study neither. How many study both?
  - **Given:** n(U) = 40; n(F) = 25; n(H) = 20; neither = 8, so \( n(F \cup H) = 32 \).
  - **Formula:** \( n(F \cup H) = n(F) + n(H) - n(F \cap H) \)
  - **Solution:** \( 32 = 25 + 20 - x \Rightarrow x = 13 \)
  - **Answer:** 13 study both.
- **"Only A"** = \( n(A) - n(A \cap B) \): here French only = 25 − 13 = 12, Hausa only = 20 − 13 = 7. Check: 12 + 13 + 7 + 8 = 40 ✓.
- **Three sets:** \( n(A \cup B \cup C) = n(A) + n(B) + n(C) - n(A \cap B) - n(A \cap C) - n(B \cap C) + n(A \cap B \cap C) \).
- **Solving three-set problems:** fill the Venn diagram **from the middle outwards** — first the region in all three (often x), then the "exactly two" regions, then the "only one" regions, then those outside — and form an equation using the total.
- **Example:** 30 students: 18 play football, 15 basketball, 12 hockey; 8 football and basketball, 6 football and hockey, 5 basketball and hockey, and 2 none. Let x play all three.
  - **Solution:** \( 28 = 18 + 15 + 12 - 8 - 6 - 5 + x = 26 + x \)
  - **Answer:** x = 2.
- **Shading:** \( A \cap B' \) is "A only"; \( (A \cup B)' \) is outside both circles; \( A' \cap B' \) is the same region (De Morgan).

## Past questions, step by step
- JAMB 2020: In a class of 40 students, 32 offer Mathematics, 24 offer Physics and 4 offer neither. How many offer both?
  - **Formula:** \( n(M \cup P) = n(M) + n(P) - n(M \cap P) \)
  - **Given:** total 40, neither 4, so \( n(M \cup P) = 36 \)
  - **Solution:** \( 36 = 32 + 24 - x \); \( x = 56 - 36 = 20 \)
  - **Answer:** 20
- JAMB 2005: U = {positive integers less than 10}, P = {prime factors of 30}. Find P′.
  - **Solution:** U = {1, 2, 3, 4, 5, 6, 7, 8, 9}; \( 30 = 2 \times 3 \times 5 \), so P = {2, 3, 5}; P′ = everything in U not in P
  - **Answer:** {1, 4, 6, 7, 8, 9}
- JAMB 1996: In a village of 500 people, 350 speak the local language and 200 speak pidgin. What percentage speak both?
  - **Solution:** \( 350 + 200 = 550 \); 550 − 500 = 50 people are counted twice, so 50 speak both; \( \dfrac{50}{500} \times 100 = 10 \)
  - **Answer:** 10%

## Common traps
- \( \{0\} \) is not empty; \( \varnothing \) has 0 elements.
- **Subsets \( 2^n \), proper subsets \( 2^n - 1 \)** (all except the set itself).
- In Venn problems, **subtract the overlap** from each total to get "only".
- Elements are not repeated: n({a, a, b}) = 2.
- "Neither" is **outside all circles** but inside the universal set.

## Quick revision
- Set notation, cardinality, set-builder notation.
- Finite, infinite, empty, universal, subsets, power set, equal and disjoint sets.
- Union, intersection, complement, difference; De Morgan's laws.
- Venn diagram formulae for two and three sets; fill from the middle.

=== Easy ways to remember ===
## In one minute
- **∪ = "or" (all together), ∩ = "and" (only shared).**
- \( n(A \cup B) = n(A) + n(B) - n(A \cap B) \).
- **A set of n elements has \( 2^n \) subsets.**

=== Step: Types of sets and subsets ===
## Set types 🧠 "Two to the n subsets"
- Empty set ∅ has no element; {0} has one.
- Universal set U holds everything being considered.
- \( A \subseteq B \): all of A is in B; ∅ and A itself are subsets of A.
- Number of subsets \( 2^n \); proper subsets \( 2^n - 1 \): {a, b, c} has 8 and 7.
- Equal sets: same elements; equivalent sets: same number of elements.

=== Step: Set operations and laws ===
## Operations 🧠 "Cup holds everything, cap holds the overlap"
- \( A \cup B \): in either; \( A \cap B \): in both; \( A' \): not in A.
- \( A - B = A \cap B' \).
- **De Morgan: break the bar, change the sign**: \( (A \cup B)' = A' \cap B' \), \( (A \cap B)' = A' \cup B' \).
- \( A \cup A' = U \); \( A \cap A' = \varnothing \).

=== Step: Venn diagram problems ===
## Venn problems 🧠 "Start in the middle, work outwards"
- Two sets: \( n(A \cup B) = n(A) + n(B) - n(A \cap B) \); "neither" goes outside.
- Class of 40, 25 French, 20 Hausa, 8 neither → both = 25 + 20 − 32 = 13.
- "Only A" = n(A) − overlap.
- Three sets: put x in the centre, then the "exactly two" regions, then the "only" regions; add up to the total.

## Quick summary
- Set notation and types.
- Operations and De Morgan's laws.
- Venn diagrams for two and three sets.

## Quick revision: memory hooks
- 🧠 **"Add, then take off the double count":** \( n(A \cup B) = n(A) + n(B) - n(A \cap B) \).
- 🧠 **"U for Union = Unite (OR); ∩ looks like n for 'aNd'":** union = in either; intersection = in both.
- 🧠 **"Fill Venn diagrams from the middle out":** all three first, then the pairs, then the singles, then "neither" outside.
- 🧠 **"Two to the n":** n elements → \( 2^n \) subsets (every element is either in or out); proper subsets \( 2^n - 1 \).
- 🧠 **De Morgan — "break the bar, change the sign":** \( (A \cup B)' = A' \cap B' \), \( (A \cap B)' = A' \cup B' \).
- 🧠 **"Neither" lives outside both circles:** neither = total − \( n(A \cup B) \).
"""
