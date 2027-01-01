r"""Further Mathematics formula sheet: every syllabus topic (the headings match
the coded topics in utils/ready_notes/further_mathematics.py PLAN). Each
formula says what its letters stand for; "⚡ Shortcut:" gives the fastest exam
route where one exists. Maths only in \( \) and \[ \].
"""

BODY = r"""
## Sets
- **Union:** \( n(A \cup B) = n(A) + n(B) - n(A \cap B) \) · three sets add the triple overlap back: \( \dots + n(A \cap B \cap C) \)
- **Subsets and power set:** \( n(P(A)) = 2^n \) ⚡ Where: \(n\) = number of elements of \(A\) ⚡ Shortcut: proper subsets \( 2^n - 1 \); non-empty proper subsets \( 2^n - 2 \)
- **Laws:** De Morgan \( (A \cup B)' = A' \cap B' \), \( (A \cap B)' = A' \cup B' \) · \( A - B = A \cap B' \) · symmetric difference \( A \triangle B = (A - B) \cup (B - A) \)
- **Cartesian product:** \( n(A \times B) = n(A) \times n(B) \)

## Surds
- **Rules:** \( \sqrt{ab} = \sqrt a\sqrt b \) · \( (a + \sqrt b)(a - \sqrt b) = a^2 - b \) ⚡ Shortcut: to rationalise, multiply by the conjugate (change the middle sign)
- **Square root of a surd:** \( \sqrt{a \pm 2\sqrt b} = \sqrt x \pm \sqrt y \) with \( x + y = a \), \( xy = b \) (\( x > y \))
- **Equal surds:** \( a + \sqrt b = c + \sqrt d \Rightarrow a = c,\ b = d \) (rational parts equal, surd parts equal)
- **Nested fractions:** \( \dfrac{1}{\sqrt a - \sqrt b} = \dfrac{\sqrt a + \sqrt b}{a - b} \)

## Binary Operations
- **Identity and inverse:** \( a * e = a \), \( a * a^{-1} = e \) ⚡ Shortcut: \( a * b = a + b - k \): \( e = k \), \( a^{-1} = 2k - a \) · \( a * b = ab/k \): \( e = k \), \( a^{-1} = k^2/a \) · \( a * b = a + b + ab \): \( e = 0 \), \( a^{-1} = -\tfrac{a}{1 + a} \)
- **Properties:** closure, commutativity \( a * b = b * a \), associativity, distributivity of \( * \) over \( \circ \): \( a * (b \circ c) = (a * b) \circ (a * c) \)
- **Groups:** closed, associative, has an identity, every element has an inverse (abelian if also commutative)
- **Modulo tables:** multiplication mod \(p\) (prime) without 0 forms a group ⚡ Shortcut: the inverse of \(a\) mod \(m\) is the \(x\) with \( ax \equiv 1 \pmod m \) — read it off the row where 1 appears

## Logical Reasoning
- **Connectives:** negation \( \sim p \) · conjunction \( p \wedge q \) (true only if both true) · disjunction \( p \vee q \) (false only if both false) · implication \( p \Rightarrow q \) (false only when \(p\) true, \(q\) false) · biconditional \( p \Leftrightarrow q \) (true when both match)
- **Related statements of \( p \Rightarrow q \):** converse \( q \Rightarrow p \) · inverse \( \sim p \Rightarrow \sim q \) · contrapositive \( \sim q \Rightarrow \sim p \) ⚡ Shortcut: only the contrapositive always means the same as the original
- **De Morgan:** \( \sim(p \wedge q) \equiv \sim p \vee \sim q \) · \( \sim(p \vee q) \equiv \sim p \wedge \sim q \) · \( p \Rightarrow q \equiv \sim p \vee q \)
- **Truth table size:** \(n\) simple statements → \( 2^n \) rows · tautology = always true, contradiction = always false

## Functions
- **Composite:** \( (f \circ g)(x) = f(g(x)) \) ⚡ Shortcut: work from the inside out — do \(g\) first
- **Inverse:** swap \(x\) and \(y\), make \(y\) the subject · \( f(f^{-1}(x)) = x \) ⚡ Shortcut: \( f(x) = \dfrac{ax + b}{cx + d} \Rightarrow f^{-1}(x) = \dfrac{-dx + b}{cx - a} \) (swap and change signs of \(a\) and \(d\))
- **Types:** one-to-one (injective), onto (surjective), both (bijective); only bijective functions have inverses
- **Domain:** exclude values giving division by zero or square roots of negatives · range = set of output values
- **Even and odd:** even \( f(-x) = f(x) \) (symmetric about the y-axis) · odd \( f(-x) = -f(x) \) (symmetric about the origin)

## Polynomial Functions
- **Remainder and factor theorems:** remainder on dividing by \( (ax - b) \) is \( f\left(\tfrac ba\right) \); factor if it is 0 ⚡ Shortcut: division by \( (x - a)(x - b) \) leaves a remainder \( px + q \): find \(p, q\) from \( f(a) \) and \( f(b) \)
- **Roots of a quadratic:** \( \alpha + \beta = -\tfrac ba \), \( \alpha\beta = \tfrac ca \) · **cubic:** \( \sum\alpha = -\tfrac ba \), \( \sum\alpha\beta = \tfrac ca \), \( \alpha\beta\gamma = -\tfrac da \)
- **New equation from roots:** \( x^2 - (\text{sum})x + \text{product} = 0 \) ⚡ Shortcut: \( \alpha^2 + \beta^2 = (\alpha + \beta)^2 - 2\alpha\beta \); \( \alpha^3 + \beta^3 = (\alpha + \beta)^3 - 3\alpha\beta(\alpha + \beta) \)
- **Nature of roots:** \( b^2 - 4ac > 0 \) real and different · \( = 0 \) equal · \( < 0 \) complex ⚡ Shortcut: "line is a tangent to the curve" → set the discriminant to 0
- **Synthetic division:** use the coefficients only (write 0 for missing powers)

## Rational Functions
- **Partial fractions:** \( \dfrac{px + q}{(x - a)(x - b)} = \dfrac{A}{x - a} + \dfrac{B}{x - b} \) ⚡ Shortcut: cover-up rule: \( A = \dfrac{pa + q}{a - b} \) (put \( x = a \) in the rest)
- **Repeated factor:** \( \dfrac{\dots}{(x - a)^2(x - b)} = \dfrac{A}{x - a} + \dfrac{B}{(x - a)^2} + \dfrac{C}{x - b} \) · quadratic factor \( \dfrac{Bx + C}{x^2 + k} \)
- **Improper fractions** (degree of top ≥ bottom): divide first
- **Asymptotes:** vertical where the denominator = 0 · horizontal \( y = \dfrac{\text{leading coefficient of top}}{\text{leading coefficient of bottom}} \) when degrees are equal, \( y = 0 \) when the bottom's degree is higher

## Indices and Logarithmic Functions
- **Laws:** \( \log_a xy = \log_a x + \log_a y \) · \( \log_a \tfrac xy = \log_a x - \log_a y \) · \( \log_a x^n = n\log_a x \) · change of base \( \log_a x = \dfrac{\log_b x}{\log_b a} \)
- **Inverse pair:** \( y = a^x \iff x = \log_a y \) · \( \ln x = \log_e x \) · \( e^{\ln x} = x \) ⚡ Shortcut: \( \log_a b \cdot \log_b a = 1 \)
- **Equations like \( a^{2x} + pa^x + q = 0 \):** put \( y = a^x \) and solve the quadratic ⚡ Shortcut: reject negative values of \(y\) (\(a^x > 0\))
- **Linear graphs from laws:** \( y = ax^n \Rightarrow \log y = n\log x + \log a \) (gradient \(n\)) · \( y = ab^x \Rightarrow \log y = x\log b + \log a \)
- **Growth and decay:** \( N = N_0e^{kt} \) ⚡ Where: \(N_0\) = starting amount, \(k\) = rate (negative for decay)

## Permutation and Combinations
- **Formulae:** \( ^nP_r = \dfrac{n!}{(n - r)!} \) · \( ^nC_r = \dfrac{n!}{r!(n - r)!} \) · \( ^nC_r = {}^nC_{n-r} \) · \( ^nC_r + {}^nC_{r-1} = {}^{n+1}C_r \) ⚡ Shortcut: \( ^nP_r = r! \times {}^nC_r \)
- **Identical items:** \( \dfrac{n!}{p!\,q!} \) · round a table \( (n - 1)! \) · necklace (can be turned over) \( \dfrac{(n - 1)!}{2} \)
- **Restrictions:** "at least one" = total − none · "together" → glue them into one block · "never together" = total − together
- **Committees:** choose from each group and multiply: e.g. 2 men from 5 and 1 woman from 4 → \( ^5C_2 \times {}^4C_1 = 40 \)

## Binomial Theorem
- **Expansion:** \( (a + b)^n = \sum_{r=0}^{n} {}^nC_r\,a^{n-r}b^r \) · general term \( T_{r+1} = {}^nC_r\,a^{n-r}b^r \) ⚡ Shortcut: term independent of \(x\): set the power of \(x\) in \( T_{r+1} \) to 0 and solve for \(r\)
- **Pascal's triangle:** coefficients for small \(n\): 1 · 1 1 · 1 2 1 · 1 3 3 1 · 1 4 6 4 1 · 1 5 10 10 5 1
- **Any index:** \( (1 + x)^n = 1 + nx + \dfrac{n(n - 1)}{2!}x^2 + \dfrac{n(n - 1)(n - 2)}{3!}x^3 + \dots \) valid for \( |x| < 1 \) ⚡ Shortcut: approximations: \( (1.02)^{10} \approx 1 + 10(0.02) + 45(0.02)^2 = 1.218 \)
- **Sum of coefficients:** put \( x = 1 \) · number of terms in \( (a + b)^n \) is \( n + 1 \) · middle term when \(n\) is even: \( T_{\frac n2 + 1} \)

## Sequences and Series
- **AP:** \( T_n = a + (n - 1)d \), \( S_n = \tfrac n2[2a + (n - 1)d] \) · **GP:** \( T_n = ar^{n-1} \), \( S_n = \dfrac{a(1 - r^n)}{1 - r} \), \( S_\infty = \dfrac{a}{1 - r} \) (\( |r| < 1 \)) ⚡ Where: \(a\) = first term, \(d\) = common difference, \(r\) = common ratio
- **Sigma sums:** \( \sum r = \tfrac{n(n + 1)}{2} \) · \( \sum r^2 = \tfrac{n(n + 1)(2n + 1)}{6} \) · \( \sum r^3 = \left[\tfrac{n(n + 1)}{2}\right]^2 \) ⚡ Shortcut: the sum of cubes is the square of the sum
- **Recurring decimals as GPs:** \( 0.\dot{4}\dot{5} = \dfrac{45/100}{1 - 1/100} = \dfrac{45}{99} \)
- **Means:** AM \( \tfrac{a + b}{2} \ge \) GM \( \sqrt{ab} \) (for positive numbers)
- **Tn from Sn:** \( T_n = S_n - S_{n-1} \)

## Matrices and Linear Transformation
- **2 × 2 inverse:** \( A^{-1} = \dfrac{1}{ad - bc}\begin{pmatrix} d & -b \\ -c & a \end{pmatrix} \) · \( (AB)^{-1} = B^{-1}A^{-1} \) ⚡ Shortcut: \( AB \ne BA \) in general; reverse the order for inverses and transposes
- **3 × 3 determinant:** expand along the row or column with the most zeros, signs \( \begin{smallmatrix} + & - & + \\ - & + & - \\ + & - & + \end{smallmatrix} \)
- **Area scale factor:** area of image = \( |\det T| \times \) area of object ⚡ Shortcut: \( \det T < 0 \) means the shape is flipped (reflection)
- **Standard transformations:** reflection in the x-axis \( \begin{pmatrix} 1 & 0 \\ 0 & -1 \end{pmatrix} \) · in the y-axis \( \begin{pmatrix} -1 & 0 \\ 0 & 1 \end{pmatrix} \) · in \( y = x \) \( \begin{pmatrix} 0 & 1 \\ 1 & 0 \end{pmatrix} \) · rotation by \(\theta\) anticlockwise \( \begin{pmatrix} \cos\theta & -\sin\theta \\ \sin\theta & \cos\theta \end{pmatrix} \) · enlargement by \(k\) \( \begin{pmatrix} k & 0 \\ 0 & k \end{pmatrix} \)
- **Find a matrix from images:** the image of \( (1, 0) \) is the first column, the image of \( (0, 1) \) the second column
- **Combined transformations:** "A then B" is the matrix \( BA \) (the first one goes on the right)
- **Eigenvalues:** solve \( \det(A - \lambda I) = 0 \) ⚡ Shortcut: for 2 × 2: \( \lambda^2 - (\text{trace})\lambda + \det A = 0 \)

## Trigonometry
- **Compound angles:** \( \sin(A \pm B) = \sin A\cos B \pm \cos A\sin B \) · \( \cos(A \pm B) = \cos A\cos B \mp \sin A\sin B \) · \( \tan(A \pm B) = \dfrac{\tan A \pm \tan B}{1 \mp \tan A\tan B} \) ⚡ Shortcut: \( \sin 15^\circ = \sin(45^\circ - 30^\circ) = \dfrac{\sqrt6 - \sqrt2}{4} \), \( \cos 15^\circ = \dfrac{\sqrt6 + \sqrt2}{4} \)
- **Double and half angles:** \( \sin 2A = 2\sin A\cos A \) · \( \cos 2A = 1 - 2\sin^2 A = 2\cos^2 A - 1 \) · \( \tan 2A = \dfrac{2\tan A}{1 - \tan^2 A} \) · t-formulae \( \sin A = \dfrac{2t}{1 + t^2} \), \( \cos A = \dfrac{1 - t^2}{1 + t^2} \) with \( t = \tan\tfrac A2 \)
- **R-form:** \( a\cos\theta + b\sin\theta = R\cos(\theta - \alpha) \), \( R = \sqrt{a^2 + b^2} \), \( \tan\alpha = \tfrac ba \) ⚡ Shortcut: greatest value \( \sqrt{a^2 + b^2} \), least \( -\sqrt{a^2 + b^2} \)
- **Sum to product:** \( \sin A + \sin B = 2\sin\tfrac{A + B}{2}\cos\tfrac{A - B}{2} \) · \( \cos A + \cos B = 2\cos\tfrac{A + B}{2}\cos\tfrac{A - B}{2} \)
- **General solutions:** \( \sin\theta = \sin\alpha \Rightarrow \theta = 180^\circ n + (-1)^n\alpha \) · \( \cos\theta = \cos\alpha \Rightarrow \theta = 360^\circ n \pm \alpha \) · \( \tan\theta = \tan\alpha \Rightarrow \theta = 180^\circ n + \alpha \)
- **Radian measure:** arc \( r\theta \), sector \( \tfrac12 r^2\theta \), segment \( \tfrac12 r^2(\theta - \sin\theta) \)

## Co-ordinate Geometry
- **Lines:** gradient \( m = \dfrac{y_2 - y_1}{x_2 - x_1} \) · perpendicular \( m_1m_2 = -1 \) · distance from \( (x_0, y_0) \) to \( ax + by + c = 0 \): \( \dfrac{|ax_0 + by_0 + c|}{\sqrt{a^2 + b^2}} \) · angle between lines \( \tan\theta = \left|\dfrac{m_1 - m_2}{1 + m_1m_2}\right| \)
- **Circle:** \( x^2 + y^2 + 2gx + 2fy + c = 0 \): centre \( (-g, -f) \), radius \( \sqrt{g^2 + f^2 - c} \) ⚡ Shortcut: tangent at \( (x_1, y_1) \) on the circle: \( xx_1 + yy_1 + g(x + x_1) + f(y + y_1) + c = 0 \)
- **Length of tangent from \( (x_1, y_1) \):** \( \sqrt{x_1^2 + y_1^2 + 2gx_1 + 2fy_1 + c} \) ⚡ Shortcut: just put the point into the circle's left-hand side and take the square root
- **Parabola** \( y^2 = 4ax \): focus \( (a, 0) \), directrix \( x = -a \) · **ellipse** \( \tfrac{x^2}{a^2} + \tfrac{y^2}{b^2} = 1 \) · **hyperbola** \( \tfrac{x^2}{a^2} - \tfrac{y^2}{b^2} = 1 \)
- **Eccentricity:** circle \( e = 0 \), ellipse \( e < 1 \), parabola \( e = 1 \), hyperbola \( e > 1 \)
- **Dividing AB in the ratio m : n:** \( \left(\dfrac{mx_2 + nx_1}{m + n}, \dfrac{my_2 + ny_1}{m + n}\right) \)

## Differentiation
- **Standard results:** \( (x^n)' = nx^{n-1} \) · \( (\sin x)' = \cos x \) · \( (\cos x)' = -\sin x \) · \( (\tan x)' = \sec^2 x \) · \( (e^{ax})' = ae^{ax} \) · \( (\ln x)' = \tfrac1x \) · \( (a^x)' = a^x\ln a \)
- **Rules:** product \( u'v + uv' \) · quotient \( \dfrac{u'v - uv'}{v^2} \) · chain \( \dfrac{dy}{dx} = \dfrac{dy}{du}\dfrac{du}{dx} \) ⚡ Shortcut: \( \dfrac{d}{dx}\ln f(x) = \dfrac{f'(x)}{f(x)} \); \( \dfrac{d}{dx}e^{f(x)} = f'(x)e^{f(x)} \)
- **Implicit:** differentiate each term; \( \dfrac{d}{dx}(y^2) = 2y\dfrac{dy}{dx} \) · **parametric:** \( \dfrac{dy}{dx} = \dfrac{dy/dt}{dx/dt} \)
- **Applications:** turning points (\( y' = 0 \)), maximum if \( y'' < 0 \) · tangents and normals · rates \( \dfrac{dV}{dt} = \dfrac{dV}{dr}\dfrac{dr}{dt} \) · small changes \( \delta y \approx y'\,\delta x \) ⚡ Shortcut: point of inflexion where \( y'' = 0 \) and changes sign
- **Motion:** \( v = \dfrac{ds}{dt} \), \( a = \dfrac{dv}{dt} \)

## Integration
- **Standard results:** \( \int x^n dx = \dfrac{x^{n+1}}{n + 1} + c \) · \( \int \tfrac1x dx = \ln|x| + c \) · \( \int e^{ax}dx = \tfrac1a e^{ax} + c \) · \( \int \sin ax\,dx = -\tfrac1a\cos ax + c \) · \( \int \cos ax\,dx = \tfrac1a\sin ax + c \) · \( \int \sec^2 x\,dx = \tan x + c \)
- **Log form:** \( \int \dfrac{f'(x)}{f(x)}dx = \ln|f(x)| + c \) ⚡ Shortcut: top is the derivative of the bottom → answer is ln(bottom)
- **By parts:** \( \int u\,dv = uv - \int v\,du \) ⚡ Shortcut: choose \(u\) by "LIATE" — Logs, Inverse trig, Algebraic, Trig, Exponential (earliest becomes \(u\))
- **Substitution:** change \(x\), \(dx\) and the limits together
- **Trig powers:** \( \sin^2 x = \tfrac12(1 - \cos 2x) \), \( \cos^2 x = \tfrac12(1 + \cos 2x) \) before integrating
- **Area and volume:** area \( \int_a^b y\,dx \) · volume about the x-axis \( \pi\int_a^b y^2 dx \) · about the y-axis \( \pi\int_c^d x^2 dy \)
- **Motion:** \( s = \int v\,dt \), \( v = \int a\,dt \)

## Statistics
- **Mean:** \( \bar x = \dfrac{\sum fx}{\sum f} \) · assumed mean \( \bar x = A + \dfrac{\sum fd}{\sum f} \) · coded \( \bar x = A + c\dfrac{\sum fu}{\sum f} \) with \( u = \dfrac{x - A}{c} \)
- **Variance and SD:** \( \sigma^2 = \dfrac{\sum fx^2}{\sum f} - \bar x^2 \) ⚡ Shortcut: coding: \( \sigma_x = c\,\sigma_u \) (adding changes nothing, multiplying scales)
- **Grouped median:** \( L + \left(\dfrac{N/2 - F}{f}\right)c \) · **mode:** \( L + \left(\dfrac{d_1}{d_1 + d_2}\right)c \) · quartiles like the median at \( N/4 \), \( 3N/4 \)
- **Spearman's rank correlation:** \( \rho = 1 - \dfrac{6\sum d^2}{n(n^2 - 1)} \) ⚡ Where: \(d\) = difference in ranks, \(n\) = number of pairs ⚡ Shortcut: tied ranks share the average of the places (two tied for 2nd → 2.5 each)
- **Product-moment correlation:** \( r = \dfrac{\sum(x - \bar x)(y - \bar y)}{\sqrt{\sum(x - \bar x)^2\sum(y - \bar y)^2}} \) · \( -1 \le r \le 1 \)
- **Regression line of y on x:** \( y - \bar y = b(x - \bar x) \), \( b = \dfrac{\sum(x - \bar x)(y - \bar y)}{\sum(x - \bar x)^2} \) ⚡ Shortcut: the line always passes through \( (\bar x, \bar y) \)

## Probability
- **Rules:** \( P(A \cup B) = P(A) + P(B) - P(A \cap B) \) · conditional \( P(A|B) = \dfrac{P(A \cap B)}{P(B)} \) · independent \( P(A \cap B) = P(A)P(B) \)
- **Binomial distribution:** \( P(X = r) = {}^nC_r\,p^rq^{n-r} \) · mean \( np \) · variance \( npq \) ⚡ Where: \(p\) = probability of success, \( q = 1 - p \), \(n\) = trials ⚡ Shortcut: "at least one" \( = 1 - q^n \)
- **Expectation:** \( E(X) = \sum xP(x) \) · \( \text{Var}(X) = E(X^2) - [E(X)]^2 \) · \( E(aX + b) = aE(X) + b \), \( \text{Var}(aX + b) = a^2\text{Var}(X) \)
- **Normal distribution:** \( z = \dfrac{x - \mu}{\sigma} \) ⚡ Where: \(\mu\) = mean, \(\sigma\) = standard deviation ⚡ Shortcut: about 68% within 1σ, 95% within 2σ, 99.7% within 3σ
- **Poisson:** \( P(X = r) = \dfrac{e^{-\lambda}\lambda^r}{r!} \), mean = variance = \( \lambda \)

## Vectors
- **Magnitude and unit vector:** \( |x\mathbf i + y\mathbf j| = \sqrt{x^2 + y^2} \) · \( \hat{\mathbf a} = \dfrac{\mathbf a}{|\mathbf a|} \)
- **Dot product:** \( \mathbf a \cdot \mathbf b = |\mathbf a||\mathbf b|\cos\theta = a_1b_1 + a_2b_2 (+ a_3b_3) \) ⚡ Shortcut: perpendicular vectors → dot product 0; angle \( \cos\theta = \dfrac{\mathbf a \cdot \mathbf b}{|\mathbf a||\mathbf b|} \)
- **Position vectors:** \( \overrightarrow{AB} = \mathbf b - \mathbf a \) · midpoint \( \tfrac12(\mathbf a + \mathbf b) \) · point dividing AB in \( m : n \): \( \dfrac{n\mathbf a + m\mathbf b}{m + n} \)
- **Parallel and collinear:** \( \mathbf a = k\mathbf b \) · A, B, C collinear when \( \overrightarrow{AB} = k\overrightarrow{BC} \)
- **Cross product (3D):** \( |\mathbf a \times \mathbf b| = |\mathbf a||\mathbf b|\sin\theta \) = area of the parallelogram ⚡ Shortcut: triangle area \( = \tfrac12|\mathbf a \times \mathbf b| \)
- **Projection of a on b:** \( \dfrac{\mathbf a \cdot \mathbf b}{|\mathbf b|} \)

## Statics
- **Resultant of forces:** add the i parts and the j parts · \( R = \sqrt{X^2 + Y^2} \), direction \( \tan\theta = \dfrac YX \)
- **Equilibrium:** resultant force 0 and total moment 0 · **Lami's theorem** for three forces \( \dfrac{P}{\sin\alpha} = \dfrac{Q}{\sin\beta} = \dfrac{R}{\sin\gamma} \) ⚡ Where: each angle is opposite its force (between the other two)
- **Friction:** \( F \le \mu R \); limiting \( F = \mu R \) · on a rough slope at the point of slipping \( \mu = \tan\theta \) ⚡ Shortcut: angle of friction \( \lambda \) with \( \tan\lambda = \mu \)
- **Moments:** moment \( = F \times \) perpendicular distance · parallel forces: take moments about the point where an unknown force acts
- **Centre of mass:** \( \bar x = \dfrac{\sum m_ix_i}{\sum m_i} \) · triangle: \( \tfrac13 \) of the height from the base (meeting of the medians) · semicircular lamina \( \dfrac{4r}{3\pi} \) from the diameter · solid hemisphere \( \tfrac38 r \) · solid cone \( \tfrac14 h \) from the base
- **Ladder problems:** resolve horizontally and vertically, then take moments about the foot

## Dynamics
- **Equations of motion:** \( v = u + at \) · \( s = ut + \tfrac12 at^2 \) · \( v^2 = u^2 + 2as \) · \( s = \tfrac12(u + v)t \)
- **Newton's second law:** \( F = ma \) · connected particles over a pulley: \( a = \dfrac{(m_1 - m_2)g}{m_1 + m_2} \), tension \( T = \dfrac{2m_1m_2g}{m_1 + m_2} \) ⚡ Shortcut: treat the whole system as one body to find \(a\), then one particle to find \(T\)
- **Momentum:** \( m_1u_1 + m_2u_2 = m_1v_1 + m_2v_2 \) · impulse \( I = Ft = mv - mu \) · Newton's law of restitution \( v_2 - v_1 = -e(u_2 - u_1) \) ⚡ Where: \(e\) = coefficient of restitution (1 perfectly elastic, 0 they stick)
- **Work, energy, power:** \( W = Fs \) · \( KE = \tfrac12 mv^2 \) · \( PE = mgh \) · \( P = Fv \) ⚡ Shortcut: at maximum speed the driving force equals the resistance, so \( v_{\max} = \dfrac{P}{\text{resistance}} \)
- **Projectiles:** time of flight \( \dfrac{2u\sin\theta}{g} \) · greatest height \( \dfrac{u^2\sin^2\theta}{2g} \) · range \( \dfrac{u^2\sin 2\theta}{g} \) (greatest at 45°) · path \( y = x\tan\theta - \dfrac{gx^2}{2u^2\cos^2\theta} \)
- **Circular motion:** \( a = \dfrac{v^2}{r} = \omega^2 r \) · \( v = \omega r \) · **SHM:** \( \ddot x = -\omega^2 x \), \( T = \dfrac{2\pi}{\omega} \), \( v^2 = \omega^2(a^2 - x^2) \)
- **Relative velocity:** \( \mathbf v_{A\text{ rel }B} = \mathbf v_A - \mathbf v_B \)
"""
