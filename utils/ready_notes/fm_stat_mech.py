"""Further Mathematics notes, part 4: Statistics, Probability, Vectors,
Statics, Dynamics."""

N = {}

N['Statistics'] = r"""
## Tabulation and graphs
- **Grouped frequency tables:** class intervals (e.g. 10–19), **class boundaries** (9.5–19.5), **class width** (upper boundary − lower boundary = 10) and **class mark** (mid-point, 14.5).
- **Histogram:** bars on class boundaries with no gaps. With **unequal class widths**, the bar height is the **frequency density** = frequency ÷ class width (area shows frequency).
- **Cumulative frequency curve (ogive):** plot cumulative frequency against the **upper class boundary**, join with a smooth curve. Read the median at \( \tfrac N2 \), the lower quartile at \( \tfrac N4 \), the upper quartile at \( \tfrac{3N}{4} \), and percentiles likewise.
- **Example:** Ages 17–19, 20–22, 23–28, 29–34, 35–43 with frequencies 6, 9, 12, 18, 18. Widths 3, 3, 6, 6, 9; densities 2, 3, 2, 3, 2 — these are the bar heights.
- **Other graphs:** bar chart, pie chart (angle \( = \tfrac{f}{N} \times 360° \)), frequency polygon (join the tops of the bars at the class marks).

## Measures of location
- **Mean:** \( \bar x = \dfrac{\sum fx}{\sum f} \), with x the class mark.
- **Assumed mean A:** \( \bar x = A + \dfrac{\sum fd}{\sum f} \), \( d = x - A \); with equal widths c, \( d = \tfrac{x - A}{c} \) and \( \bar x = A + c\dfrac{\sum fd}{\sum f} \).
- **Example:** Lengths 1.0–1.1, 1.2–1.3, 1.4–1.5, 1.6–1.7, 1.8–1.9 m with frequencies 2, 3, 8, 5, 2 and assumed mean 1.45.
  - **Given:** class marks 1.05, 1.25, 1.45, 1.65, 1.85; d = −0.4, −0.2, 0, 0.2, 0.4
  - **Solution:** \( \sum fd = -0.8 - 0.6 + 0 + 1.0 + 0.8 = 0.4 \); \( \bar x = 1.45 + \tfrac{0.4}{20} \)
  - **Answer:** \( \bar x = 1.47 \) m
- **Median (grouped):** \( L + \left(\dfrac{\frac N2 - F}{f_m}\right)c \), where L is the lower boundary of the median class, F the cumulative frequency before it, \( f_m \) its frequency and c its width.
- **Mode (grouped):** \( L + \left(\dfrac{\Delta_1}{\Delta_1 + \Delta_2}\right)c \), with \( \Delta_1, \Delta_2 \) the differences between the modal frequency and the frequencies before and after.

## Measures of dispersion
- **Range** = highest − lowest; **interquartile range** \( Q_3 - Q_1 \); **semi-interquartile range** \( \tfrac12(Q_3 - Q_1) \).
- **Mean deviation:** \( \dfrac{\sum f|x - \bar x|}{\sum f} \).
- **Variance** \( \sigma^2 = \dfrac{\sum f(x - \bar x)^2}{\sum f} = \dfrac{\sum fx^2}{\sum f} - \bar x^2 \); **standard deviation** \( \sigma = \sqrt{\text{variance}} \). With an assumed mean: \( \sigma = c\sqrt{\dfrac{\sum fd^2}{\sum f} - \left(\dfrac{\sum fd}{\sum f}\right)^2} \).
- **Coefficient of variation:** \( \dfrac{\sigma}{\bar x} \times 100\% \).
- **Example:** The mean of 1, 4, k, k + 4 and 11 is k + 1. Find k and the standard deviation.
  - **Solution:** \( \dfrac{20 + 2k}{5} = k + 1 \Rightarrow 20 + 2k = 5k + 5 \Rightarrow k = 5 \); numbers 1, 4, 5, 9, 11, mean 6; squared deviations 25, 4, 1, 9, 25
  - **Answer:** \( k = 5 \); \( \sigma = \sqrt{\tfrac{64}{5}} \approx 3.58 \)
- Adding a constant to every value changes the mean but not the standard deviation; multiplying by k multiplies both by k.

## Correlation and regression
- A **scatter diagram** shows the relationship; the **line of best fit** passes through \( (\bar x, \bar y) \).
- **Spearman's rank correlation:** \( \rho = 1 - \dfrac{6\sum d^2}{n(n^2 - 1)} \), where d is the difference in ranks. ρ near +1: strong positive; near −1: strong negative; near 0: little relationship. Tied values share the mean of their ranks.
- **Example:** Two judges rank five contestants: X: 1, 4, 3, 5, 2; Y: 3, 2, 4, 5, 1.
  - **Solution:** d = −2, 2, −1, 0, 1; \( \sum d^2 = 4 + 4 + 1 + 0 + 1 = 10 \); \( \rho = 1 - \dfrac{60}{5 \times 24} \)
  - **Answer:** \( \rho = 0.5 \) — a moderate positive agreement
- **Regression line of y on x:** \( y - \bar y = b(x - \bar x) \) with \( b = \dfrac{\sum (x - \bar x)(y - \bar y)}{\sum (x - \bar x)^2} \). Use it to estimate y for a given x (best within the range of the data).

## Past questions, step by step
- WAEC 2022: Groups of 20, 16 and 14 students have mean heights 1.67 m, 1.50 m and 1.40 m. Find the mean of all.
  - **Formula:** combined mean = total ÷ total number = \( \dfrac{\sum n\bar x}{\sum n} \)
  - **Solution:** \( 20 \times 1.67 = 33.4 \); \( 16 \times 1.50 = 24 \); \( 14 \times 1.40 = 19.6 \); \( \dfrac{33.4 + 24 + 19.6}{50} = \dfrac{77}{50} = 1.54 \)
  - **Answer:** 1.54 m
  - **Watch out:** averaging 1.67, 1.50 and 1.40 directly (1.52) ignores the group sizes.
- WAEC 2015: A boy found the mean of 8 numbers as 20, but used 17 instead of 25. Find the correct mean.
  - **Solution:** wrong total \( = 8 \times 20 = 160 \); correct total \( = 160 - 17 + 25 = 168 \); \( 168 \div 8 = 21 \)
  - **Answer:** 21
- WAEC 2006: The mean age of n men is 50. Two men aged 55 and 63 leave, and the mean falls by 1. Find n.
  - **Solution:** \( 50n - 118 = 49(n - 2) \); \( 50n - 118 = 49n - 98 \); \( n = 20 \)
  - **Answer:** 20
- WAEC 2012: Find the variance of 3, 7, 6, 2, 8, 5, 9, 1, 4, 10.
  - **Solution:** these are 1 to 10 in a different order; mean 5.5; \( \dfrac{\sum x^2}{n} - \bar x^2 = \dfrac{385}{10} - 30.25 = 8.25 \)
  - **Answer:** 8.25

## Common traps
- Use class **marks** for the mean and **upper boundaries** for the ogive.
- Unequal widths: plot frequency density, not frequency.
- Spearman: square the rank differences; \( n(n^2 - 1) \), not \( n^2 - 1 \).
- The standard deviation is the square root of the variance.

## Quick revision
- Boundaries, widths, class marks; histograms and ogives.
- Mean with an assumed mean; grouped median and mode.
- Variance \( \tfrac{\sum fx^2}{\sum f} - \bar x^2 \); standard deviation.
- Spearman \( 1 - \tfrac{6\sum d^2}{n(n^2 - 1)} \); line of best fit through the means.

=== Easy ways to remember ===
## In one minute
- **Mean = A + average deviation.**
- **Ogive: upper boundaries; median at N/2.**
- **Spearman: 1 − 6Σd² over n(n² − 1).**

=== Step: Tables and graphs ===
## Showing data 🧠 "Boundaries for bars, upper boundaries for the ogive"
- 10–19 has boundaries 9.5–19.5, width 10, class mark 14.5.
- Unequal widths: height = frequency ÷ width.
- Ogive: cumulative frequency at each upper boundary; read the median at N/2.
- Quartiles at N/4 and 3N/4; percentiles at p% of N.

=== Step: Averages and spread ===
## Location and dispersion 🧠 "Assume, deviate, correct"
- \( \bar x = A + \tfrac{\sum fd}{\sum f} \): lengths with A = 1.45 give 1.47 m.
- Grouped median: \( L + \tfrac{N/2 - F}{f_m}c \).
- Variance: mean of the squares minus the square of the mean.
- 1, 4, 5, 9, 11 have mean 6 and standard deviation about 3.58.

=== Step: Correlation ===
## Relationships 🧠 "Rank, subtract, square, add"
- \( \rho = 1 - \tfrac{6\sum d^2}{n(n^2 - 1)} \); five contestants with \( \sum d^2 = 10 \) give 0.5.
- Line of best fit passes through \( (\bar x, \bar y) \).
- ρ close to ±1 means a strong relationship.
- Estimate from the line only inside the range of the data.

## Quick summary
- Frequency tables, histograms and ogives.
- Mean, median, mode, quartiles, variance and standard deviation.
- Scatter diagrams, Spearman's rank correlation and regression.

## Quick revision: memory hooks
- 🧠 **"Total = mean × number"** — the key to every "added, removed, mistaken" question.
- 🧠 **"Combined mean weighs the groups"** — never average the averages.
- 🧠 **Variance "mean of squares minus square of mean"; SD is its square root.**
- 🧠 **Consecutive whole numbers: variance \( \tfrac{n^2 - 1}{12} \)** — for 1 to 10: \( \tfrac{99}{12} = 8.25 \).
- 🧠 **Correlation r is always between −1 and 1**: +1 perfect rise, −1 perfect fall, 0 no link.
"""

N['Probability'] = r"""
## Meaning of probability
- \( P(E) = \dfrac{\text{number of favourable outcomes}}{\text{number of possible outcomes}} \) for equally likely outcomes; \( 0 \le P(E) \le 1 \); \( P(E') = 1 - P(E) \).
- **Relative frequency (experimental probability):** \( \dfrac{\text{number of times E happened}}{\text{number of trials}} \).
- **Sample space:** the list of all outcomes. Two dice: 36 outcomes. A sum of 7 happens in 6 ways (\( \tfrac16 \)); a sum of 4 in 3 ways (\( \tfrac1{12} \)). P(sum 7 on the first throw and 4 on the second) \( = \tfrac16 \times \tfrac{1}{12} = \tfrac{1}{72} \).
- **Sampling with and without replacement:** from p, q, r, s choose two: with replacement 16 ordered pairs; without replacement 12 ordered pairs (or 6 unordered).

## Addition and multiplication laws
- **Mutually exclusive** events (cannot happen together): \( P(A \text{ or } B) = P(A) + P(B) \).
- **In general:** \( P(A \cup B) = P(A) + P(B) - P(A \cap B) \).
- **Independent** events: \( P(A \text{ and } B) = P(A) \times P(B) \).
- **Conditional:** \( P(A \mid B) = \dfrac{P(A \cap B)}{P(B)} \).
- **Example:** P(Kunle solves) = \( \tfrac13 \), P(Tayo solves) = \( \tfrac15 \). P(only one solves)?
  - **Solution:** \( \tfrac13 \cdot \tfrac45 + \tfrac23 \cdot \tfrac15 = \tfrac{4}{15} + \tfrac{2}{15} \)
  - **Answer:** \( \tfrac{6}{15} = \tfrac25 \)
- **Example:** Ago, Sulley and Musa gain admission with probabilities \( \tfrac45, \tfrac34, \tfrac23 \). P(none) = \( \tfrac15 \cdot \tfrac14 \cdot \tfrac13 = \tfrac{1}{60} \); P(only Ago and Sulley) = \( \tfrac45 \cdot \tfrac34 \cdot \tfrac13 = \tfrac15 \).
- **"At least one"** \( = 1 - P(\text{none}) \).
- **Events from a table:** \( P(M) = \tfrac12 \), \( P(N) = \tfrac{9}{20} \), \( P(M \cap N) = \tfrac{11}{50} \) give \( P(M \cap N') = \tfrac12 - \tfrac{11}{50} = \tfrac{14}{50} = \tfrac{7}{25} \).

## Without replacement and selections
- Probabilities change after each draw. A bag has 10 red and 8 green; two drawn without replacement: P(one of each) \( = 2 \times \tfrac{10}{18} \times \tfrac{8}{17} = \tfrac{80}{153} \).
- **Using combinations:** \( P = \dfrac{\text{ways to choose the wanted items}}{\text{ways to choose any}} \). 4 red, 6 blue, 8 green; three drawn: P(all green) \( = \dfrac{{}^8C_3}{{}^{18}C_3} = \dfrac{56}{816} = \dfrac{7}{102} \).
- A **tree diagram** shows each stage; multiply along branches, add the branches you want.

## The binomial distribution
- For n independent trials with success probability p (and \( q = 1 - p \)): \( P(X = r) = {}^nC_r\, p^r q^{n - r} \). Mean np, variance npq.
- **Example:** 8% of screws are defective. In a sample of 10, find P(at least 3 defective) to 2 d.p.
  - **Given:** n = 10, p = 0.08, q = 0.92
  - **Solution:** \( P(0) = 0.92^{10} = 0.4344 \); \( P(1) = 10(0.08)(0.92)^9 = 0.3777 \); \( P(2) = 45(0.08)^2(0.92)^8 = 0.1478 \); \( P(\ge 3) = 1 - 0.9599 \)
  - **Answer:** \( \approx 0.04 \)
- **Example:** P(a man wins a race) = 0.8, four races. P(all) \( = 0.8^4 = 0.4096 \); P(none) \( = 0.2^4 = 0.0016 \); P(at most 3) \( = 1 - 0.4096 = 0.5904 \).
- **Example:** A fair die thrown 6 times: P(exactly three sixes) \( = 20\left(\tfrac16\right)^3\left(\tfrac56\right)^3 \approx 0.054 \).

## The Poisson distribution
- For rare events with mean λ in an interval: \( P(X = r) = \dfrac{e^{-\lambda}\lambda^r}{r!} \); mean = variance = λ.
- It approximates the binomial when n is large and p small, with \( \lambda = np \).

## Past questions, step by step
- WAEC 2009: P, Q and R hit a target with probabilities \( \tfrac12 \), \( \tfrac13 \) and \( \tfrac34 \). Find P(exactly two hit).
  - **Method:** list each way, multiply along it, then add the ways.
  - **Solution:** P, Q hit, R misses: \( \tfrac12 \times \tfrac13 \times \tfrac14 = \tfrac{1}{24} \); P, R hit, Q misses: \( \tfrac12 \times \tfrac23 \times \tfrac34 = \tfrac{6}{24} \); Q, R hit, P misses: \( \tfrac12 \times \tfrac13 \times \tfrac34 = \tfrac{3}{24} \); total \( = \tfrac{10}{24} = \tfrac{5}{12} \)
  - **Answer:** \( \tfrac{5}{12} \)
- WAEC 2012: A box has 4 red and 3 blue balls. Two are picked without replacement. Find P(one red and one blue).
  - **Solution:** red then blue: \( \tfrac47 \times \tfrac36 = \tfrac{12}{42} \); blue then red: \( \tfrac37 \times \tfrac46 = \tfrac{12}{42} \); total \( = \tfrac{24}{42} = \tfrac47 \)
  - **Answer:** \( \tfrac47 \)
- WAEC 2009: 3 defective bulbs are mixed with 7 good ones. Two are chosen. Find P(both good).
  - **Solution:** \( \tfrac{7}{10} \times \tfrac69 = \tfrac{42}{90} = \tfrac{7}{15} \)
  - **Answer:** \( \tfrac{7}{15} \)
- WAEC 2024: The parents of 7 in every 10 students are farmers. If 12 students are chosen, find P(exactly 8 have farmer parents).
  - **Formula (binomial):** \( P(X = r) = {^nC_r}\,p^r q^{n-r} \)
  - **Solution:** n = 12, r = 8, p = 0.7, q = 0.3; \( {^{12}C_8} = 495 \); \( 495 \times 0.7^8 \times 0.3^4 \); \( = 495 \times 0.05765 \times 0.0081 \approx 0.2311 \)
  - **Answer:** 0.2311

## Common traps
- Add for "or" (mutually exclusive), multiply for "and" (independent).
- "Only A" means A happens and the others do not: multiply by the complements.
- Without replacement, reduce the numbers after each draw.
- "At least" and "at most": use the complement when it is shorter.
- In the binomial formula the powers of p and q add up to n.

## Quick revision
- \( P(E') = 1 - P(E) \); \( P(A \cup B) = P(A) + P(B) - P(A \cap B) \).
- Independent: multiply. Conditional: \( P(A \mid B) = \tfrac{P(A \cap B)}{P(B)} \).
- Selections: \( \tfrac{{}^aC_r \cdots}{{}^nC_r} \).
- Binomial \( {}^nC_r p^r q^{n - r} \); Poisson \( \tfrac{e^{-\lambda}\lambda^r}{r!} \).

=== Easy ways to remember ===
## In one minute
- **Or → add; and → multiply.**
- **At least one = 1 − none.**
- **Binomial: choose, success to the r, failure to the rest.**

=== Step: Basic probability ===
## Counting outcomes 🧠 "Wanted over total"
- Two dice have 36 outcomes; sum 7 in 6 ways.
- \( P(E') = 1 - P(E) \).
- With replacement the numbers stay the same; without, they drop.
- Relative frequency = times it happened ÷ trials.

=== Step: Combining events ===
## And, or, only 🧠 "Multiply along, add across"
- Only one of two solves: \( \tfrac13 \cdot \tfrac45 + \tfrac23 \cdot \tfrac15 = \tfrac25 \).
- None of three: multiply the three failure probabilities.
- \( P(M \cap N') = P(M) - P(M \cap N) \).
- Use combinations for committees chosen at random.

=== Step: Binomial and Poisson ===
## Repeated trials 🧠 "nCr pʳ qⁿ⁻ʳ"
- 10 screws, 8% defective: P(at least 3) ≈ 0.04.
- At most 3 wins of 4 = 1 − P(4 wins).
- Mean np, variance npq.
- Poisson for rare events: \( \tfrac{e^{-\lambda}\lambda^r}{r!} \).

## Quick summary
- Probability, sample spaces and relative frequency.
- Addition, multiplication and conditional probability.
- Binomial and Poisson distributions.

## Quick revision: memory hooks
- 🧠 **"Along the branch multiply, across the branches add."**
- 🧠 **"Without replacement the bottom drops by one"** (and the top too if it's the same colour).
- 🧠 **"Either order counts":** one red and one blue = RB + BR.
- 🧠 **Binomial "choose, success to r, failure to the rest":** \( {^nC_r}p^r q^{n-r} \), with q = 1 − p.
- 🧠 **"Certain = 1":** "white or red" from a bag of only white and red balls → probability 1.
"""

N['Vectors'] = r"""
## Scalars, vectors and representation
- A **scalar** has size only (mass, speed, time); a **vector** has size and direction (displacement, velocity, force).
- Ways to write a vector: column \( \begin{pmatrix} 3 \\ 4 \end{pmatrix} \), components \( 3\mathbf{i} + 4\mathbf{j} \), or magnitude and bearing, e.g. (10 N, 090°).
- **Magnitude:** \( |x\mathbf i + y\mathbf j| = \sqrt{x^2 + y^2} \). **Direction:** \( \tan\theta = \tfrac yx \) (check the quadrant).
- **From bearing to components:** a vector of size r on bearing θ is \( (r\sin\theta)\mathbf i + (r\cos\theta)\mathbf j \).
- **Example:** Write \( r = (10\ \text{N}, 090°) \) and \( q = (8\ \text{N}, 135°) \) as column vectors and find \( r + q \).
  - **Solution:** \( r = \begin{pmatrix} 10\sin 90° \\ 10\cos 90° \end{pmatrix} = \begin{pmatrix} 10 \\ 0 \end{pmatrix} \); \( q = \begin{pmatrix} 8\sin 135° \\ 8\cos 135° \end{pmatrix} = \begin{pmatrix} 5.657 \\ -5.657 \end{pmatrix} \)
  - **Answer:** \( r + q = \begin{pmatrix} 15.657 \\ -5.657 \end{pmatrix} \)

## Algebra of vectors
- Add and subtract component by component; a scalar multiplies each component. \( 4m + 2n - 3p \) with \( m = 3\mathbf i - 2\mathbf j \), \( n = 2\mathbf i - 3\mathbf j \), \( p = -\mathbf i + 6\mathbf j \): \( (12 + 4 + 3)\mathbf i + (-8 - 6 - 18)\mathbf j = 19\mathbf i - 32\mathbf j \).
- **Parallel vectors:** one is a scalar multiple of the other. **Collinear points** P, Q, R: \( \overrightarrow{PQ} = k\overrightarrow{QR} \).
- **Equal vectors:** equal components — use this to find unknown scalars: \( m\begin{pmatrix} 2 \\ 1 \end{pmatrix} + n\begin{pmatrix} -1 \\ 2 \end{pmatrix} = \begin{pmatrix} 5 \\ -4 \end{pmatrix} \Rightarrow 2m - n = 5,\ m + 2n = -4 \Rightarrow m = \tfrac65, n = -\tfrac{13}{5} \).

## Unit vectors and position vectors
- **Unit vector** along a: \( \hat a = \dfrac{a}{|a|} \). A vector of size k along a is \( k\hat a \).
- **Example:** Find r with \( |r| = 15 \) in the direction of \( 2p + 3q \), where \( p = 4\mathbf i - 3\mathbf j \), \( q = -\mathbf i + 5\mathbf j \).
  - **Solution:** \( 2p + 3q = 5\mathbf i + 9\mathbf j \); \( |5\mathbf i + 9\mathbf j| = \sqrt{106} \)
  - **Answer:** \( r = \dfrac{15}{\sqrt{106}}(5\mathbf i + 9\mathbf j) \)
- **Position vector** of A: \( \overrightarrow{OA} \). Then \( \overrightarrow{AB} = \overrightarrow{OB} - \overrightarrow{OA} \) ("end minus start").
- **Dividing a line:** if K divides LM in the ratio 2 : 3, \( \overrightarrow{OK} = \dfrac{3\overrightarrow{OL} + 2\overrightarrow{OM}}{5} \). For L = 5i + 6j and M = 13i + 4j: \( \overrightarrow{OK} = \dfrac{(15 + 26)\mathbf i + (18 + 8)\mathbf j}{5} = 8.2\mathbf i + 5.2\mathbf j \).
- **Parallelogram ABCN:** \( \overrightarrow{ON} = \overrightarrow{OA} + \overrightarrow{OC} - \overrightarrow{OB} \).

## Resolution and composition
- Resolve each vector into i and j components, add the components, then find the magnitude and direction of the resultant.
- **Example:** Find the resultant of 3 N along j, 4 N along \( -\mathbf i + \mathbf j \), and 2 N along \( \mathbf i + \mathbf j \).
  - **Solution:** \( 3\mathbf j + \tfrac{4}{\sqrt2}(-\mathbf i + \mathbf j) + \tfrac{2}{\sqrt2}(\mathbf i + \mathbf j) = -\sqrt2\,\mathbf i + (3 + 3\sqrt2)\mathbf j \)
  - **Answer:** magnitude \( \sqrt{2 + (7.243)^2} \approx 7.4 \) N

## Scalar (dot) product
- \( a \cdot b = |a||b|\cos\theta = a_1b_1 + a_2b_2 \). **Perpendicular** vectors: \( a \cdot b = 0 \).
- **Angle:** \( \cos\theta = \dfrac{a \cdot b}{|a||b|} \).
- **Example:** Find the angle between \( a = \begin{pmatrix} -3 \\ 4 \end{pmatrix} \) and \( b = \begin{pmatrix} -8 \\ -15 \end{pmatrix} \).
  - **Solution:** \( a \cdot b = 24 - 60 = -36 \); \( |a| = 5 \), \( |b| = 17 \); \( \cos\theta = -\tfrac{36}{85} \)
  - **Answer:** \( \theta \approx 115.1° \)
- **Finding a constant:** \( x = 3\mathbf i - \mathbf j \), \( y = 2\mathbf i + k\mathbf j \), \( \cos\theta = \tfrac{\sqrt5}{5} \): \( \dfrac{6 - k}{\sqrt{10}\sqrt{4 + k^2}} = \dfrac{1}{\sqrt5} \Rightarrow (6 - k)^2 = 2(4 + k^2) \Rightarrow k^2 + 12k - 28 = 0 \Rightarrow k = 2 \) or \( -14 \).
- **Work done** by a force F through displacement d is \( F \cdot d \).

## Vector (cross) product
- \( a \times b \) has size \( |a||b|\sin\theta \) and is perpendicular to both. In the plane, with \( a = a_1\mathbf i + a_2\mathbf j \), \( b = b_1\mathbf i + b_2\mathbf j \): \( |a \times b| = |a_1b_2 - a_2b_1| \).
- **Area of a parallelogram** with sides a and b \( = |a \times b| \); triangle: half of it.

## Past questions, step by step
- WAEC 2009: A and B have position vectors 2i + j and −i + 4j. Find |AB|.
  - **Formula:** \( \overrightarrow{AB} = \mathbf{b} - \mathbf{a} \) ("end minus start")
  - **Solution:** \( \overrightarrow{AB} = (-1 - 2)\mathbf{i} + (4 - 1)\mathbf{j} = -3\mathbf{i} + 3\mathbf{j} \); \( |AB| = \sqrt{9 + 9} = \sqrt{18} = 3\sqrt2 \)
  - **Answer:** \( 3\sqrt2 \)
- WAEC 2024: \( \mathbf p = \begin{pmatrix} 2 \\ 4 \end{pmatrix} \), \( \mathbf q = \begin{pmatrix} 10 \\ -1 \end{pmatrix} \). Find r such that 2p − 3r = q.
  - **Solution:** \( 3\mathbf r = 2\mathbf p - \mathbf q \); \( = \begin{pmatrix} 4 - 10 \\ 8 + 1 \end{pmatrix} = \begin{pmatrix} -6 \\ 9 \end{pmatrix} \); \( \mathbf r = \begin{pmatrix} -2 \\ 3 \end{pmatrix} \)
  - **Answer:** \( \begin{pmatrix} -2 \\ 3 \end{pmatrix} \)
- WAEC 2020: Find the unit vector opposite to the resultant of \( F_1 = -2\mathbf i - 3\mathbf j \) and \( F_2 = 5\mathbf i - \mathbf j \).
  - **Solution:** resultant \( = 3\mathbf i - 4\mathbf j \); magnitude \( = \sqrt{9 + 16} = 5 \); opposite direction: change both signs
  - **Answer:** \( \tfrac15(-3\mathbf i + 4\mathbf j) \)
- WAEC 2017: Find the magnitude and direction (bearing) of \( \mathbf p = 5\mathbf i - 12\mathbf j \).
  - **Solution:** \( |\mathbf p| = \sqrt{25 + 144} = 13 \); the vector points east 5 and south 12; angle below east \( = \tan^{-1}\tfrac{12}{5} = 67.38° \); bearing \( = 90° + 67.38° = 157.38° \)
  - **Answer:** (13, 157.38°)

## Common traps
- \( \overrightarrow{AB} = \mathbf b - \mathbf a \), not \( \mathbf a - \mathbf b \).
- Bearings: i-component uses sin, j-component uses cos.
- Check the quadrant when finding direction from tan.
- A unit vector has magnitude 1: divide by the magnitude.

## Quick revision
- Magnitude \( \sqrt{x^2 + y^2} \); unit vector \( \tfrac{a}{|a|} \).
- \( \overrightarrow{AB} = \overrightarrow{OB} - \overrightarrow{OA} \); ratio formula for dividing lines.
- Dot product \( a_1b_1 + a_2b_2 = |a||b|\cos\theta \); perpendicular when 0.
- Cross product gives areas.

=== Easy ways to remember ===
## In one minute
- **End minus start.**
- **Bearing to components: sin for i, cos for j.**
- **Dot product zero means perpendicular.**

=== Step: Components and magnitude ===
## Writing vectors 🧠 "Sin across, cos up (for bearings)"
- (8 N, 135°) is \( 8\sin 135°\,\mathbf i + 8\cos 135°\,\mathbf j = 5.657\mathbf i - 5.657\mathbf j \).
- Magnitude \( \sqrt{x^2 + y^2} \); direction from \( \tan\theta = \tfrac yx \).
- \( 4m + 2n - 3p = 19\mathbf i - 32\mathbf j \).
- Equal vectors: equate the i parts and the j parts.

=== Step: Unit and position vectors ===
## Directions and points 🧠 "End minus start"
- \( \hat a = \tfrac{a}{|a|} \); size 15 along \( 5\mathbf i + 9\mathbf j \) is \( \tfrac{15}{\sqrt{106}}(5\mathbf i + 9\mathbf j) \).
- \( \overrightarrow{AB} = \overrightarrow{OB} - \overrightarrow{OA} \).
- K dividing LM in 2 : 3: \( \tfrac{3L + 2M}{5} \).
- Collinear: one connecting vector is a multiple of another.

=== Step: Dot and cross products ===
## Angles and areas 🧠 "Dot for angles, cross for areas"
- \( \cos\theta = \tfrac{a \cdot b}{|a||b|} \): (−3, 4) and (−8, −15) meet at about 115.1°.
- Perpendicular: \( a \cdot b = 0 \).
- Area of a parallelogram: \( |a_1b_2 - a_2b_1| \).
- Work done = F · d.

## Quick summary
- Scalars, vectors and their representation.
- Vector algebra, unit and position vectors, resolution.
- Scalar and vector products.

## Quick revision: memory hooks
- 🧠 **"End minus start":** \( \overrightarrow{AB} = \mathbf b - \mathbf a \).
- 🧠 **Magnitude "Pythagoras":** \( |a\mathbf i + b\mathbf j| = \sqrt{a^2 + b^2} \). Unit vector = vector ÷ its magnitude.
- 🧠 **Dot product zero → perpendicular:** \( a_1b_1 + a_2b_2 = 0 \).
- 🧠 **Angle between: \( \cos\theta = \dfrac{\mathbf a \cdot \mathbf b}{|\mathbf a||\mathbf b|} \).**
- 🧠 **Bearings start at north and turn clockwise**; check which convention the question uses before resolving.
"""

N['Statics'] = r"""
## Forces and their resultant
- A **force** is a vector (newtons, N). Weight = mg (vertically down); tension acts along a string away from the body; the normal reaction is perpendicular to the surface; friction acts along the surface against the motion (or the tendency to move).
- **Resultant:** add the forces as vectors. With bearings, resolve: \( (F, \theta) \to (F\sin\theta)\mathbf i + (F\cos\theta)\mathbf j \).
- **Example:** Find the resultant of \( F_1 = (18\ \text{N}, 330°) \), \( F_2 = (10\ \text{N}, 090°) \), \( F_3 = (25\ \text{N}, 180°) \).
  - **Solution:** i: \( 18\sin 330° + 10 + 0 = -9 + 10 = 1 \); j: \( 18\cos 330° + 0 - 25 = 15.588 - 25 = -9.412 \)
  - **Answer:** magnitude \( \sqrt{1 + 88.59} \approx 9.5 \) N, bearing \( 180° - \tan^{-1}\tfrac{1}{9.412} \approx 173.9° \)
- **Two forces** P and Q at angle θ: \( R^2 = P^2 + Q^2 + 2PQ\cos\theta \).
- **Example:** Two forces of 10 N and 12 N have a resultant of 15 N. Find the angle between them: \( 225 = 100 + 144 + 240\cos\theta \Rightarrow \cos\theta = -\tfrac{19}{240} \Rightarrow \theta \approx 94.5° \).

## Equilibrium
- A particle is in **equilibrium** when the resultant force is zero: \( \sum F_x = 0 \) and \( \sum F_y = 0 \). The force that keeps a system in equilibrium (the **equilibrant**) is equal and opposite to the resultant.
- **Example:** Forces \( (4\ \text{N}, 030°) \) and \( (10\ \text{N}, 300°) \) act on a particle. Find the force that keeps it in equilibrium.
  - **Solution:** resultant: i \( = 2 - 8.660 = -6.660 \); j \( = 3.464 + 5 = 8.464 \)
  - **Answer:** equilibrant \( = 6.66\mathbf i - 8.46\mathbf j \) (about 10.8 N on a bearing of about 141.8°)
- **Lami's theorem:** three forces in equilibrium: \( \dfrac{P}{\sin\alpha} = \dfrac{Q}{\sin\beta} = \dfrac{R}{\sin\gamma} \), each angle being **opposite** its force (between the other two).
- **Example:** A 12 kg mass hangs on a string pulled aside by a horizontal force R so that the string makes 45° with the vertical (g = 10). Find T and R.
  - **Solution:** the angles between the forces are 135° (T and weight), 90° (R and weight) and 135° (T and R): \( \dfrac{T}{\sin 90°} = \dfrac{120}{\sin 135°} = \dfrac{R}{\sin 135°} \)
  - **Answer:** \( T = 169.7 \) N, \( R = 120 \) N
- **Two strings:** a body of weight W hangs from strings at angles α and β to the vertical: resolve horizontally \( T_1\sin\alpha = T_2\sin\beta \) and vertically \( T_1\cos\alpha + T_2\cos\beta = W \).

## Moments
- **Moment** of a force about a point = force × perpendicular distance from the point to its line of action (N m). Clockwise and anticlockwise moments have opposite signs.
- **A rigid body is in equilibrium** when (1) the resultant force is zero and (2) the total moment about **any** point is zero.
- A **uniform** beam's weight acts at its midpoint. Take moments about a point where an unknown force acts, so it disappears.
- **Example:** A uniform beam AB, 4 m long and weighing 350 N, rests on supports at A and B. A load of 1000 N hangs 1 m from A. Find the reactions.
  - **Formula:** clockwise moments = anticlockwise moments; sum of reactions = total weight
  - **Solution:** moments about A: \( 4R_B = 350(2) + 1000(1) = 1700 \Rightarrow R_B = 425 \); \( R_A = 1350 - 425 \)
  - **Answer:** \( R_A = 925 \) N, \( R_B = 425 \) N
- **Example:** A see-saw is pivoted at its middle. Richard (60 kg) sits 2 m on one side; John and Philip sit 3 m and 4 m on the other side. Moments: \( 60(2) = 3m_J + 4m_P \).
- **About to tilt:** the reaction at the far support becomes zero.

## Friction
- **Limiting friction** \( F = \mu R \) (R the normal reaction, μ the coefficient of friction); before slipping \( F \le \mu R \).
- **On a rough incline** at angle θ: normal reaction \( R = mg\cos\theta \); the component of the weight down the slope is \( mg\sin\theta \).
- **Example:** A 40 kg body on a rough plane inclined at 30° is pushed by 420 N up the slope. Weight component down the slope \( = 400\sin 30° = 200 \) N (g = 10); \( R = 400\cos 30° = 346.4 \) N. If it is about to move up, friction acts down: \( 420 = 200 + F \Rightarrow F = 220 \) N, so \( \mu = \tfrac{220}{346.4} \approx 0.64 \).
- **Smooth plane:** no friction; the force along the slope needed to hold a mass m is \( mg\sin\theta \) (5 kg on 30°: 25 N with g = 10).
- **Angle of friction** λ: \( \tan\lambda = \mu \); a body rests on a rough incline when \( \tan\theta \le \mu \).

## Past questions, step by step
- WAEC 2011: Forces of 10 N and 15 N act at 120° to each other. Find the resultant.
  - **Formula:** \( R^2 = P^2 + Q^2 + 2PQ\cos\theta \) (θ = angle **between** the forces)
  - **Solution:** \( R^2 = 100 + 225 + 2(10)(15)\cos 120° \); \( = 325 - 150 = 175 \); \( R = \sqrt{175} = 5\sqrt7 \)
  - **Answer:** \( 5\sqrt7 \) N
- WAEC 2020: F = 3i − 12j, R = 7i + 5j and N = pi + qj keep a body in equilibrium. Find p and q.
  - **Fact:** in equilibrium the forces add up to zero.
  - **Solution:** i: \( 3 + 7 + p = 0 \Rightarrow p = -10 \); j: \( -12 + 5 + q = 0 \Rightarrow q = 7 \)
  - **Answer:** p = −10, q = 7
- WAEC 2023: A uniform beam PQ, 80 cm long and weighing 60 N, rests on a support X with PX = 30 cm. A mass m kg at P keeps it level. Find m (g = 10).
  - **Method:** take moments about the support.
  - **Solution:** the weight acts at the middle, 40 cm from P, so 10 cm beyond X; clockwise: \( 60 \times 10 = 600 \); anticlockwise: \( mg \times 30 \); \( 30mg = 600 \Rightarrow mg = 20 \) N; \( m = 2 \) kg
  - **Answer:** 2.0 kg
- WAEC 2009: Forces (10 N, 090°) and (6 N, 180°) act on a body. Find the resultant.
  - **Solution:** 090° is east and 180° is south, so the forces are at right angles; \( R = \sqrt{10^2 + 6^2} = \sqrt{136} \approx 11.66 \)
  - **Answer:** 11.7 N

## Common traps
- In Lami's theorem use the angle **between the other two forces**, not the angle with the vertical.
- Moments use the **perpendicular** distance.
- Friction opposes the motion or tendency to move: decide the direction first.
- Use g as the question says (9.8 or 10).

## Quick revision
- Resultant by components; \( R^2 = P^2 + Q^2 + 2PQ\cos\theta \).
- Equilibrium: \( \sum F_x = 0 \), \( \sum F_y = 0 \); equilibrant = −resultant.
- Lami: force ÷ sine of the opposite angle.
- Moments: clockwise = anticlockwise; friction \( F \le \mu R \).

=== Easy ways to remember ===
## In one minute
- **Resolve, add, combine.**
- **Lami: each force over the sine of the angle facing it.**
- **Take moments about the unknown you don't want.**

=== Step: Resultant forces ===
## Adding forces 🧠 "Sin for i, cos for j"
- (18 N, 330°), (10 N, 090°), (25 N, 180°) give about 9.5 N.
- Two forces: \( R^2 = P^2 + Q^2 + 2PQ\cos\theta \).
- Direction from tan, checking the quadrant.
- The equilibrant is the resultant reversed.

=== Step: Equilibrium and Lami ===
## Balanced forces 🧠 "Opposite angle under each force"
- Three forces: \( \tfrac{P}{\sin\alpha} = \tfrac{Q}{\sin\beta} = \tfrac{R}{\sin\gamma} \).
- 12 kg at 45°: T = 169.7 N, R = 120 N.
- Two strings: resolve horizontally and vertically, solve the two equations.
- Sum of components in each direction is zero.

=== Step: Moments and friction ===
## Turning and gripping 🧠 "Clockwise = anticlockwise; F ≤ μR"
- Moment = force × perpendicular distance.
- Uniform beam: weight at the middle.
- Rough incline: \( R = mg\cos\theta \), slope component \( mg\sin\theta \).
- About to slip: friction is exactly μR.

## Quick summary
- Forces, resultants and equilibrium.
- Lami's theorem and strings.
- Moments and friction.

## Quick revision: memory hooks
- 🧠 **"Equilibrium = everything cancels":** sum of i-parts 0, sum of j-parts 0, and (for a beam) clockwise moments = anticlockwise moments.
- 🧠 **Moment = force × perpendicular distance** from the pivot.
- 🧠 **"Uniform beam weighs in the middle."**
- 🧠 **Two forces: \( R^2 = P^2 + Q^2 + 2PQ\cos\theta \)** — 90° → Pythagoras; equal forces at θ → \( R = 2P\cos\tfrac{\theta}{2} \).
- 🧠 **Friction "μR at most":** limiting friction \( F = \mu R \).
"""

N['Dynamics'] = r"""
## Concepts of motion
- **Displacement** s (m), **velocity** v (m s⁻¹), **acceleration** a (m s⁻²) are vectors; distance and speed are their sizes.
- **Calculus links:** \( v = \dfrac{ds}{dt} \), \( a = \dfrac{dv}{dt} \); \( s = \int v\,dt \), \( v = \int a\,dt \). At rest: v = 0. Maximum velocity: a = 0.
- **Example:** \( S = t^2 - 6t + 5 \). The velocity \( v = 2t - 6 \) is zero at t = 3 s; the acceleration is 2 m s⁻² throughout.
- **Example:** \( 20X = 4t^2 + t^3 \): \( v = \tfrac{1}{20}(8t + 3t^2) \); at t = 15 s, \( v = \tfrac{120 + 675}{20} = 39.75 \) m s⁻¹.
- **Average acceleration during the 4th second** = \( v(4) - v(3) \).
- **Graphs:** gradient of a displacement–time graph = velocity; gradient of a velocity–time graph = acceleration; area under a velocity–time graph = distance.
- **Relative velocity and composition of velocities:** \( v_{A \text{ rel } B} = v_A - v_B \); velocities add as vectors.

## Equations of uniformly accelerated motion
- \( v = u + at \); \( s = ut + \tfrac12 at^2 \); \( v^2 = u^2 + 2as \); \( s = \tfrac12(u + v)t \).
- **Example:** A car accelerates at 3 m s⁻² for 6 s and reaches 33 m s⁻¹. Find the distance.
  - **Solution:** \( u = 33 - 18 = 15 \); \( s = \tfrac12(15 + 33)(6) \)
  - **Answer:** 144 m
- **Example:** A bus slows from 45 m s⁻¹ to 5 m s⁻¹ with retardation 10 m s⁻²: \( 25 = 2025 - 20s \Rightarrow s = 100 \) m.
- **Under gravity** (take up as positive, \( a = -g \)): projected up at 30 m s⁻¹ with g = 10: maximum height \( \tfrac{u^2}{2g} = 45 \) m; time up 3 s; back to the ground after 6 s; height 40 m when \( 40 = 30t - 5t^2 \Rightarrow t = 2 \) s or 4 s.
- **Example:** A stone is thrown down at 20 m s⁻¹ from a 45 m tower: \( 45 = 20t + 5t^2 \Rightarrow t^2 + 4t - 9 = 0 \Rightarrow t \approx 1.61 \) s; \( v^2 = 400 + 900 \Rightarrow v \approx 36.1 \) m s⁻¹.

## Newton's laws
- **First law:** a body stays at rest or moves with constant velocity unless a resultant force acts.
- **Second law:** \( F = ma \) (resultant force = mass × acceleration).
- **Third law:** action and reaction are equal and opposite.
- **Example:** A bucket of mass 8 kg is pulled up by a rope with tension 150 N (g = 10): \( 150 - 80 = 8a \Rightarrow a = 8.75 \) m s⁻².
- **Example:** Forces \( 6\mathbf i + 2\mathbf j \), \( 5\mathbf i + 4\mathbf j \), \( 4\mathbf i - \mathbf j \) act on 5 kg at rest on a smooth plane: \( F = 15\mathbf i + 5\mathbf j \), \( a = 3\mathbf i + \mathbf j \), \( v = (3\mathbf i + \mathbf j)t \); after 4 s, \( |v| = 4\sqrt{10} \approx 12.6 \) m s⁻¹.
- **Lifts:** going up with acceleration a: \( R - mg = ma \); going down: \( mg - R = ma \).
- **Inclined planes:** on a smooth slope, acceleration down the slope is \( g\sin\theta \); thrown up a smooth 30° slope it decelerates at \( g\sin 30° = 5 \) m s⁻².
- **Connected particles** (pulleys): write \( F = ma \) for each particle, with the same tension and acceleration, and solve.

## Impulse and momentum
- **Momentum** p = mv (kg m s⁻¹). **Impulse** = Ft = change in momentum = \( mv - mu \).
- **Example:** A 0.1 kg particle changes velocity from 40 j to 30 i m s⁻¹: change in momentum \( = 0.1(30\mathbf i - 40\mathbf j) = 3\mathbf i - 4\mathbf j \), magnitude 5 N s.
- **Conservation of momentum** in a collision: \( m_1u_1 + m_2u_2 = m_1v_1 + m_2v_2 \). If they move together, \( v = \dfrac{m_1u_1 + m_2u_2}{m_1 + m_2} \).
- **Example:** 3 kg at 8 m s⁻¹ hits a body moving at 5 m s⁻¹ in the same direction; together they move at 6 m s⁻¹: \( 24 + 5m = 6(3 + m) \Rightarrow m = 6 \) kg.
- **Example:** A 0.084 kg bullet is fired into a 20 kg block at rest, and they move together at 0.24 m s⁻¹: \( 0.084u = 20.084(0.24) \Rightarrow u \approx 57.4 \) m s⁻¹.
- **Opposite directions:** give one velocity a negative sign.
- Loss of kinetic energy in a collision \( = \tfrac12\sum mu^2 - \tfrac12\sum mv^2 \).

## Projectiles
- Horizontal and vertical motion are independent. Launched at speed u, angle α to the horizontal: \( x = ut\cos\alpha \); \( y = ut\sin\alpha - \tfrac12 gt^2 \).
- **Time of flight** \( \dfrac{2u\sin\alpha}{g} \); **greatest height** \( \dfrac{u^2\sin^2\alpha}{2g} \); **range** \( \dfrac{u^2\sin 2\alpha}{g} \) (greatest at 45°).
- **Thrown horizontally** from a height h: time from \( h = \tfrac12 gt^2 \); distance = ut. A stone thrown at 30 m s⁻¹ from a 50 m cliff (g = 10): \( t = \sqrt{10} \approx 3.16 \) s, distance ≈ 94.9 m.

## Past questions, step by step
- WAEC 2009: A force F raises the speed of a 12 kg body from 5 m/s to 35 m/s in 5 s. Find F.
  - **Formula:** \( a = \dfrac{v - u}{t} \); \( F = ma \)
  - **Solution:** \( a = \dfrac{35 - 5}{5} = 6 \); \( F = 12 \times 6 = 72 \)
  - **Answer:** 72 N
- WAEC 2009: \( v = 3t^2 - 2t + 1 \). Find the acceleration at t = 3 s.
  - **Solution:** \( a = \dfrac{dv}{dt} = 6t - 2 \); at t = 3: \( 18 - 2 = 16 \)
  - **Answer:** 16 m/s²
- WAEC 2010: Two particles start together with speeds 4 m/s and 5 m/s at 60° to each other. Find the distance between them after 2 s.
  - **Solution:** distances 8 m and 10 m; cosine rule: \( d^2 = 64 + 100 - 2(8)(10)\cos 60° \); \( = 164 - 80 = 84 \); \( d = \sqrt{84} = 2\sqrt{21} \)
  - **Answer:** \( 2\sqrt{21} \) m
- WAEC 2008: A 5 kg body's velocity changes from \( \begin{pmatrix} 1 \\ 3 \end{pmatrix} \) to \( \begin{pmatrix} 4 \\ 7 \end{pmatrix} \). Find the size of its change in momentum.
  - **Solution:** \( \Delta\mathbf v = \begin{pmatrix} 3 \\ 4 \end{pmatrix} \); \( |\Delta\mathbf v| = 5 \); \( m|\Delta\mathbf v| = 5 \times 5 = 25 \)
  - **Answer:** 25 Ns

## Common traps
- Choose a positive direction and keep the signs consistent (retardation is negative a).
- F in F = ma is the **resultant** force.
- Momentum is a vector: opposite directions have opposite signs.
- Convert grams to kilograms and km/h to m s⁻¹.

## Quick revision
- \( v = u + at \), \( s = ut + \tfrac12 at^2 \), \( v^2 = u^2 + 2as \).
- \( v = \tfrac{ds}{dt} \), \( a = \tfrac{dv}{dt} \).
- \( F = ma \); lifts and slopes.
- Impulse = change in momentum; conservation in collisions.
- Projectiles: time, height and range formulas.

=== Easy ways to remember ===
## In one minute
- **suvat: pick the equation without the unknown you don't need.**
- **Resultant force = ma.**
- **Momentum before = momentum after.**

=== Step: Motion and suvat ===
## Uniform acceleration 🧠 "Write s, u, v, a, t first"
- List the known and unknown quantities, then choose the equation.
- 3 m s⁻² for 6 s up to 33 m s⁻¹: u = 15, s = 144 m.
- Upwards at 30 m s⁻¹: max height 45 m, back after 6 s.
- From calculus: v = ds/dt and a = dv/dt; at rest when v = 0.

=== Step: Newton's laws ===
## Forces and acceleration 🧠 "Net force = mass × acceleration"
- Bucket: \( T - mg = ma \): 150 − 80 = 8a gives 8.75 m s⁻².
- Vector forces: add them, divide by m, then \( v = u + at \).
- Smooth slope: acceleration \( g\sin\theta \).
- Lift going up with acceleration a: \( R = m(g + a) \).

=== Step: Momentum and projectiles ===
## Collisions and flight 🧠 "Before = after; across and up are separate"
- Together after impact: \( v = \tfrac{m_1u_1 + m_2u_2}{m_1 + m_2} \).
- Impulse = \( mv - mu \).
- Thrown horizontally: fall time from \( h = \tfrac12 gt^2 \), distance = ut.
- Range \( \tfrac{u^2\sin 2\alpha}{g} \), greatest at 45°.

## Quick summary
- Displacement, velocity, acceleration and their graphs.
- Equations of motion and Newton's laws.
- Impulse, momentum, collisions and projectiles.

## Quick revision: memory hooks
- 🧠 **"SUVAT — pick the equation without the letter you don't know":** \( v = u + at \), \( s = ut + \tfrac12at^2 \), \( v^2 = u^2 + 2as \), \( s = \tfrac{(u + v)}{2}t \).
- 🧠 **"F = ma links forces to motion"**; resisting forces make a negative.
- 🧠 **Calculus chain "s → v → a" (differentiate) and back "a → v → s" (integrate).**
- 🧠 **Impulse = change in momentum = Ft = m(v − u).**
- 🧠 **Grams to kilograms first:** 28 g = 0.028 kg.
- 🧠 **Lift at constant velocity: reaction = weight** (no acceleration → forces balance).
"""
