"""Mathematics notes: calculus (differentiation and its uses, integration)
and statistics (data, averages, dispersion, permutations and combinations,
probability)."""

N = {}

N['Differentiation'] = r"""
## Limits
- The **limit** of f(x) as x approaches a, written \( \lim_{x \to a} f(x) \), is the value f(x) gets closer and closer to as x gets closer to a.
- **Method 1 — substitute:** if putting x = a gives a proper number, that is the limit: \( \lim_{x \to 2}(3x + 1) = 7 \).
- **Method 2 — factorise and cancel** when substitution gives \( \tfrac00 \):
  - **Example:** \( \lim_{x \to 3}\dfrac{x^2 - 9}{x - 3} \). **Solution:** \( \dfrac{(x - 3)(x + 3)}{x - 3} = x + 3 \to 6 \). **Answer:** 6.
- **Limits at infinity:** divide every term by the highest power of x: \( \lim_{x \to \infty}\dfrac{3x^2 + 1}{2x^2 - x} = \dfrac{3}{2} \).
- **A useful limit:** \( \lim_{x \to 0}\dfrac{\sin x}{x} = 1 \) (x in radians).

## Differentiation from first principles
- The **derivative** \( \dfrac{dy}{dx} \) (or f′(x)) is the **gradient of the curve** at a point — the rate at which y changes with x.
- **First principles:** \( \dfrac{dy}{dx} = \lim_{\delta x \to 0}\dfrac{f(x + \delta x) - f(x)}{\delta x} \).
- **Example:** for \( y = x^2 \): \( \dfrac{(x + h)^2 - x^2}{h} = \dfrac{2xh + h^2}{h} = 2x + h \to 2x \). So \( \dfrac{d}{dx}x^2 = 2x \).

## Rules of differentiation
- **Power rule:** \( \dfrac{d}{dx}x^n = nx^{n-1} \) — **multiply by the power, then reduce the power by one**.
  - \( \dfrac{d}{dx}x^5 = 5x^4 \); \( \dfrac{d}{dx}\sqrt x = \dfrac{d}{dx}x^{\frac12} = \dfrac{1}{2\sqrt x} \); \( \dfrac{d}{dx}\dfrac{1}{x^2} = -2x^{-3} = -\dfrac{2}{x^3} \).
- **Constant:** \( \dfrac{d}{dx}c = 0 \); constant multiple: \( \dfrac{d}{dx}(kx^n) = knx^{n-1} \); \( \dfrac{d}{dx}(ax) = a \).
- **Sum rule:** differentiate term by term: \( \dfrac{d}{dx}(4x^3 - 5x^2 + 7x - 2) = 12x^2 - 10x + 7 \).
- **Rewrite before differentiating:** \( y = \dfrac{x^3 + 2}{x} = x^2 + 2x^{-1} \Rightarrow \dfrac{dy}{dx} = 2x - \dfrac{2}{x^2} \).
- **Chain rule** (function of a function): \( \dfrac{dy}{dx} = \dfrac{dy}{du} \times \dfrac{du}{dx} \).
  - **Example:** \( y = (3x^2 + 1)^4 \). **Solution:** let \( u = 3x^2 + 1 \); \( \dfrac{dy}{dx} = 4u^3 \times 6x \). **Answer:** \( 24x(3x^2 + 1)^3 \).
- **Product rule:** \( \dfrac{d}{dx}(uv) = u\dfrac{dv}{dx} + v\dfrac{du}{dx} \).
  - **Example:** \( y = x^2(2x + 1)^3 \): \( \dfrac{dy}{dx} = x^2 \cdot 6(2x + 1)^2 + (2x + 1)^3 \cdot 2x \).
- **Quotient rule:** \( \dfrac{d}{dx}\left(\dfrac uv\right) = \dfrac{v\dfrac{du}{dx} - u\dfrac{dv}{dx}}{v^2} \).
  - **Example:** \( y = \dfrac{x}{x + 1} \): \( \dfrac{dy}{dx} = \dfrac{(x + 1)(1) - x(1)}{(x + 1)^2} = \dfrac{1}{(x + 1)^2} \).

## Trigonometric functions
- \( \dfrac{d}{dx}\sin x = \cos x \); \( \dfrac{d}{dx}\cos x = -\sin x \); \( \dfrac{d}{dx}\tan x = \sec^2 x \) (x in radians).
- With the chain rule: \( \dfrac{d}{dx}\sin ax = a\cos ax \); \( \dfrac{d}{dx}\cos ax = -a\sin ax \).
  - **Example:** \( \dfrac{d}{dx}(\sin 3x) = 3\cos 3x \); \( \dfrac{d}{dx}(2\cos 5x) = -10\sin 5x \).
  - \( \dfrac{d}{dx}\sin^2 x = 2\sin x\cos x \) (chain rule with u = sin x).
- **Also useful:** \( \dfrac{d}{dx}e^x = e^x \); \( \dfrac{d}{dx}e^{ax} = ae^{ax} \); \( \dfrac{d}{dx}\ln x = \dfrac1x \).

## Gradient of a curve and equations of tangents
- The gradient of the curve at a point = **the value of \( \dfrac{dy}{dx} \) at that x**.
- **Example:** find the gradient of \( y = x^3 - 2x \) at x = 2. **Solution:** \( \dfrac{dy}{dx} = 3x^2 - 2 = 10 \). **Answer:** 10.
- **Tangent** at \( (x_1, y_1) \): \( y - y_1 = m(x - x_1) \) with \( m = \dfrac{dy}{dx} \) there. **Normal:** perpendicular to the tangent, gradient \( -\dfrac1m \).
- **Second derivative** \( \dfrac{d^2y}{dx^2} \): differentiate again. For \( y = x^3 \), \( \dfrac{dy}{dx} = 3x^2 \), \( \dfrac{d^2y}{dx^2} = 6x \).

## Past questions, step by step
- JAMB 2014: If \( y = 4x^3 - 2x^2 + x \), find \( \dfrac{dy}{dx} \).
  - **Formula:** \( \dfrac{d}{dx}x^n = nx^{n-1} \), term by term
  - **Solution:** \( 4x^3 \to 12x^2 \); \( -2x^2 \to -4x \); \( x \to 1 \)
  - **Answer:** \( 12x^2 - 4x + 1 \)
- JAMB 2011: Differentiate \( (2x + 1)(3x + 1) \).
  - **Method:** expand first (quicker than the product rule here).
  - **Solution:** \( (2x + 1)(3x + 1) = 6x^2 + 5x + 1 \); \( \dfrac{dy}{dx} = 12x + 5 \)
  - **Answer:** 12x + 5
- JAMB 1996: If \( y = 3\cos\left(\tfrac{x}{3}\right) \), find \( \dfrac{dy}{dx} \) at \( x = \tfrac{3\pi}{2} \).
  - **Formula (chain rule):** \( \dfrac{d}{dx}\cos(ax) = -a\sin(ax) \)
  - **Solution:** \( \dfrac{dy}{dx} = 3 \times \left(-\tfrac13\right)\sin\tfrac{x}{3} = -\sin\tfrac{x}{3} \); at \( x = \tfrac{3\pi}{2} \): \( -\sin\tfrac{\pi}{2} = -1 \)
  - **Answer:** −1
- JAMB 2012: If \( y = x^2 - \dfrac1x \), find \( \dfrac{dy}{dx} \).
  - **Solution:** write \( \tfrac1x = x^{-1} \); \( y = x^2 - x^{-1} \); \( \dfrac{dy}{dx} = 2x + x^{-2} = 2x + \dfrac{1}{x^2} \)
  - **Answer:** \( 2x + \dfrac{1}{x^2} \)

## Common traps
- **Bring the power down, then subtract one** — \( \dfrac{d}{dx}x^{-2} = -2x^{-3} \), not \( -2x^{-1} \).
- **A constant differentiates to 0**; \( \dfrac{d}{dx}(5x) = 5 \).
- \( \dfrac{d}{dx}\cos x = -\sin x \) (minus sign).
- **Don't differentiate a quotient term by term** — divide first or use the quotient rule.
- Chain rule: don't forget to multiply by the derivative of the inside.

## Quick revision
- Limits by substitution, factorising, or dividing by the highest power.
- First principles.
- Power, sum, chain, product and quotient rules.
- Derivatives of sin, cos, tan (and \( e^x \), ln x).
- Gradients, tangents and normals; second derivatives.

=== Easy ways to remember ===
## In one minute
- \( \dfrac{d}{dx}x^n = nx^{n-1} \): **down by one, out in front**.
- **Sin → cos, cos → −sin.**
- **Chain: outside derivative × inside derivative.**

=== Step: Limits and first principles ===
## Limits 🧠 "Substitute; if 0/0, factorise"
- \( \lim_{x \to 2}(3x + 1) = 7 \).
- \( \lim_{x \to 3}\dfrac{x^2 - 9}{x - 3} = \lim (x + 3) = 6 \).
- At infinity, divide by the highest power: \( \dfrac{3x^2 + 1}{2x^2 - x} \to \tfrac32 \).
- First principles: \( \lim_{h \to 0}\dfrac{f(x + h) - f(x)}{h} \) gives \( 2x \) for \( x^2 \).

=== Step: The power rule ===
## Power rule 🧠 "Power to the front, power minus one"
- \( x^5 \to 5x^4 \); \( 4x^3 \to 12x^2 \); \( 7x \to 7 \); constants → 0.
- Roots and fractions as powers first: \( \sqrt x = x^{\frac12} \to \tfrac{1}{2\sqrt x} \); \( \tfrac{1}{x^2} = x^{-2} \to -\tfrac{2}{x^3} \).
- Divide out fractions before differentiating: \( \tfrac{x^3 + 2}{x} = x^2 + 2x^{-1} \).
- Gradient at a point: put x into \( \tfrac{dy}{dx} \).

=== Step: Chain, product, quotient and trig ===
## Harder rules 🧠 "Chain: out × in; product: first × d(second) + second × d(first)"
- \( (3x^2 + 1)^4 \to 4(3x^2 + 1)^3 \times 6x \).
- Product: \( u v' + v u' \); quotient: \( \dfrac{v u' - u v'}{v^2} \) (bottom × d-top minus top × d-bottom).
- \( \sin x \to \cos x \); \( \cos x \to -\sin x \); \( \sin 3x \to 3\cos 3x \).
- Tangent: \( y - y_1 = m(x - x_1) \); normal gradient \( -\tfrac1m \).

## Quick summary
- Limits and first principles.
- The rules of differentiation.
- Trigonometric derivatives and tangents.

## Quick revision: memory hooks
- 🧠 **"Bring the power down, take one off":** \( x^n \to nx^{n-1} \). Constants vanish.
- 🧠 **"Roots and fractions become powers first":** \( \sqrt x = x^{1/2} \), \( \tfrac{1}{x^2} = x^{-2} \).
- 🧠 **Trig cycle "sin → cos → −sin → −cos → sin":** each derivative is the next one round.
- 🧠 **Chain rule "outside, then inside":** derivative of the outside × derivative of the inside.
- 🧠 **Product rule "first d-second plus second d-first":** \( uv' + vu' \).
- 🧠 **Quotient rule "low d-high minus high d-low, over low squared":** \( \dfrac{vu' - uv'}{v^2} \).
"""

N['Application of differentiation'] = r"""
## Rate of change
- \( \dfrac{dy}{dx} \) is the **rate of change of y with respect to x**. Most often the variable is time t.
- **Motion:** if s is displacement at time t:
  - **velocity** \( v = \dfrac{ds}{dt} \);
  - **acceleration** \( a = \dfrac{dv}{dt} = \dfrac{d^2s}{dt^2} \).
  - The body is **momentarily at rest** when v = 0.
- **Example:** a particle moves so that \( s = t^3 - 6t^2 + 9t \) m. Find its velocity and acceleration at t = 4 s, and when it is at rest.
  - **Formula:** \( v = \dfrac{ds}{dt} \), \( a = \dfrac{dv}{dt} \)
  - **Solution:** \( v = 3t^2 - 12t + 9 \); at t = 4, v = 48 − 48 + 9 = 9; \( a = 6t - 12 \); at t = 4, a = 12. At rest: \( 3(t^2 - 4t + 3) = 0 \Rightarrow t = 1 \) or 3.
  - **Answer:** v = 9 m/s, a = 12 m/s²; at rest at t = 1 s and t = 3 s.
- **Connected rates of change** (chain rule): \( \dfrac{dy}{dt} = \dfrac{dy}{dx} \times \dfrac{dx}{dt} \).
  - **Example:** the radius of a circle increases at 0.5 cm/s. How fast is the area increasing when r = 4 cm?
  - **Given:** \( A = \pi r^2 \); \( \dfrac{dr}{dt} = 0.5 \).
  - **Solution:** \( \dfrac{dA}{dt} = \dfrac{dA}{dr} \times \dfrac{dr}{dt} = 2\pi r \times 0.5 = 2\pi(4)(0.5) \)
  - **Answer:** \( 4\pi \approx 12.6 \) cm²/s
  - **Example:** a sphere's volume grows at 10 cm³/s; when r = 5 cm, \( \dfrac{dV}{dt} = 4\pi r^2\dfrac{dr}{dt} \Rightarrow \dfrac{dr}{dt} = \dfrac{10}{100\pi} = \dfrac{1}{10\pi} \) cm/s.
- **Small changes (approximation):** \( \delta y \approx \dfrac{dy}{dx}\,\delta x \). If \( y = x^2 \) and x changes from 3 to 3.01, \( \delta y \approx 2(3)(0.01) = 0.06 \).
- **Marginal cost and revenue** in economics are the derivatives of total cost and total revenue.

## Turning points: maxima and minima
- At a **turning (stationary) point** the tangent is horizontal: \( \dfrac{dy}{dx} = 0 \).
- **Deciding the nature:**
  - **Second-derivative test:** if \( \dfrac{d^2y}{dx^2} < 0 \) → **maximum**; if \( \dfrac{d^2y}{dx^2} > 0 \) → **minimum**; if = 0, test further.
  - **Sign test:** gradient goes **+ → 0 → −** at a maximum and **− → 0 → +** at a minimum.
- **Example:** find the turning points of \( y = x^3 - 3x^2 - 9x + 5 \) and their nature.
  - **Solution:** \( \dfrac{dy}{dx} = 3x^2 - 6x - 9 = 3(x - 3)(x + 1) = 0 \Rightarrow x = 3 \) or −1. \( \dfrac{d^2y}{dx^2} = 6x - 6 \): at x = −1 it is −12 (max), y = −1 − 3 + 9 + 5 = 10; at x = 3 it is 12 (min), y = 27 − 27 − 27 + 5 = −22.
  - **Answer:** maximum (−1, 10); minimum (3, −22).
- **Quadratics:** \( y = ax^2 + bx + c \) has its turning point at \( x = -\dfrac{b}{2a} \) — a minimum if a > 0, a maximum if a < 0. \( y = 5 + 4x - x^2 \): x = 2, maximum value 9.

## Maximum and minimum problems
- **Method:** (1) write the quantity to be made largest or smallest in terms of **one** variable (use the given condition to remove the other); (2) differentiate and set equal to zero; (3) check it is a maximum or minimum; (4) answer the question asked.
- **Example:** the sum of two positive numbers is 20. Find them if their product is a maximum.
  - **Solution:** x + y = 20, P = x(20 − x) = 20x − x²; \( \dfrac{dP}{dx} = 20 - 2x = 0 \Rightarrow x = 10 \); \( \dfrac{d^2P}{dx^2} = -2 < 0 \) (max).
  - **Answer:** 10 and 10 (maximum product 100).
- **Example:** a rectangular field is fenced on three sides with 100 m of wire, a wall forming the fourth side. Find the greatest area.
  - **Solution:** sides x, x and 100 − 2x; \( A = x(100 - 2x) = 100x - 2x^2 \); \( \dfrac{dA}{dx} = 100 - 4x = 0 \Rightarrow x = 25 \).
  - **Answer:** 25 m × 50 m, area 1 250 m².
- **Example:** an open box is made from a 12 cm square sheet by cutting squares of side x from each corner. \( V = x(12 - 2x)^2 \); \( \dfrac{dV}{dx} = (12 - 2x)(12 - 6x) = 0 \Rightarrow x = 2 \) (x = 6 gives no box). **Maximum volume** = 2 × 8² = 128 cm³.
- **Maximum height of a projectile:** if \( h = 30t - 5t^2 \), \( \dfrac{dh}{dt} = 30 - 10t = 0 \Rightarrow t = 3 \) s, h = 45 m.

## Past questions, step by step
- JAMB 1996: Find the maximum value of \( f(x) = 2 + x - x^2 \).
  - **Method:** set f′(x) = 0 to find x, then put that x back into f(x).
  - **Solution:** \( f'(x) = 1 - 2x = 0 \Rightarrow x = \tfrac12 \); \( f\left(\tfrac12\right) = 2 + \tfrac12 - \tfrac14 = \tfrac94 \)
  - **Answer:** \( \tfrac94 \)
- JAMB 1978: Find the minimum point of \( y = x^2 - 6x + 5 \).
  - **Solution:** \( \dfrac{dy}{dx} = 2x - 6 = 0 \Rightarrow x = 3 \); \( y = 9 - 18 + 5 = -4 \); \( \dfrac{d^2y}{dx^2} = 2 > 0 \), so it is a minimum
  - **Answer:** (3, −4)
- JAMB 2009: A particle's distance from a fixed point is \( s = t^3 - t^2 - t + 5 \) cm. Find the minimum distance.
  - **Solution:** \( \dfrac{ds}{dt} = 3t^2 - 2t - 1 = (3t + 1)(t - 1) = 0 \); time is positive, so t = 1; \( \dfrac{d^2s}{dt^2} = 6t - 2 = 4 > 0 \) → minimum; \( s = 1 - 1 - 1 + 5 = 4 \)
  - **Answer:** 4.0 cm
- JAMB 1996: Find the rate of change of the volume of a hemisphere with respect to its radius when r = 2.
  - **Formula:** \( V = \tfrac23\pi r^3 \)
  - **Solution:** \( \dfrac{dV}{dr} = 2\pi r^2 \); at r = 2: \( 2\pi \times 4 = 8\pi \)
  - **Answer:** 8π

## Common traps
- At a turning point **dy/dx = 0**, not y = 0.
- **Second derivative negative = maximum** (think of a frown ∩); positive = minimum (a smile ∪).
- After finding x, **substitute back into y** for the maximum or minimum **value**.
- Reject values that make no sense (negative lengths, a box with no base).
- Velocity is ds/dt; acceleration is dv/dt — not ds/dt twice multiplied.

## Quick revision
- Rate of change; velocity and acceleration from displacement; at rest when v = 0.
- Connected rates of change with the chain rule; small changes.
- Turning points: dy/dx = 0; nature from the second derivative or the sign of the gradient.
- Optimisation problems in one variable.

=== Easy ways to remember ===
## In one minute
- **Differentiate s → v → a.**
- **Turning point: dy/dx = 0.**
- **Second derivative: negative → max, positive → min.**

=== Step: Rates of change and motion ===
## Motion 🧠 "Displacement, velocity, acceleration — differentiate down the line"
- \( v = \tfrac{ds}{dt} \), \( a = \tfrac{dv}{dt} \); at rest when v = 0.
- \( s = t^3 - 6t^2 + 9t \): v = 9 m/s and a = 12 m/s² at t = 4; at rest at t = 1 and 3.
- Connected rates: \( \tfrac{dA}{dt} = \tfrac{dA}{dr} \times \tfrac{dr}{dt} \): circle with r = 4 growing at 0.5 → \( 4\pi \) cm²/s.
- Small change: \( \delta y \approx \tfrac{dy}{dx}\delta x \).

=== Step: Turning points ===
## Maxima and minima 🧠 "Frown is a maximum, smile is a minimum"
- Set \( \tfrac{dy}{dx} = 0 \) and solve.
- \( \tfrac{d^2y}{dx^2} < 0 \) maximum; > 0 minimum.
- \( y = x^3 - 3x^2 - 9x + 5 \): max (−1, 10), min (3, −22).
- Quadratic turning point at \( x = -\tfrac{b}{2a} \).

=== Step: Optimisation problems ===
## Best value problems 🧠 "One variable, differentiate, zero, check, answer"
- Use the condition to write the quantity in one variable.
- Sum 20, maximum product → 10 and 10.
- Fence 100 m on three sides → 25 m by 50 m, 1 250 m².
- Box from a 12 cm square → x = 2 cm, 128 cm³.
- Projectile \( h = 30t - 5t^2 \): highest at t = 3 s, h = 45 m.

## Quick summary
- Rates of change, motion and connected rates.
- Turning points and their nature.
- Maximum and minimum problems.

## Quick revision: memory hooks
- 🧠 **"Flat at the top and the bottom":** at a turning point the gradient is 0 → set \( \tfrac{dy}{dx} = 0 \).
- 🧠 **"Second derivative: negative frowns (max), positive smiles (min)."**
- 🧠 **"Find x, then go back for y":** the question may want the point, the x-value, or the maximum **value** (y).
- 🧠 **Motion chain "s → v → a":** differentiate distance for velocity, velocity for acceleration.
- 🧠 **Quadratic shortcut:** \( ax^2 + bx + c \) turns at \( x = -\tfrac{b}{2a} \).
"""

N['Integration'] = r"""
## Integration as the reverse of differentiation
- **Integration** undoes differentiation: if \( \dfrac{dy}{dx} = f(x) \), then \( y = \int f(x)\,dx \).
- Because constants differentiate to zero, every **indefinite integral** has a **constant of integration c**.
- **Power rule:** \( \int x^n\,dx = \dfrac{x^{n+1}}{n + 1} + c \) (n ≠ −1) — **add one to the power, then divide by the new power**.
  - \( \int x^3\,dx = \dfrac{x^4}{4} + c \); \( \int 6x^2\,dx = 2x^3 + c \); \( \int 5\,dx = 5x + c \).
  - \( \int \sqrt x\,dx = \int x^{\frac12}\,dx = \tfrac23 x^{\frac32} + c \); \( \int \dfrac{1}{x^2}\,dx = \int x^{-2}\,dx = -\dfrac1x + c \).
- **Sums:** integrate term by term: \( \int (3x^2 - 4x + 7)\,dx = x^3 - 2x^2 + 7x + c \).
- **Expand or divide first:** \( \int (x + 2)^2\,dx = \int (x^2 + 4x + 4)\,dx = \tfrac{x^3}{3} + 2x^2 + 4x + c \); \( \int \dfrac{x^3 + x}{x}\,dx = \int (x^2 + 1)\,dx \).
- **Special case:** \( \int \dfrac1x\,dx = \ln|x| + c \); also \( \int e^x\,dx = e^x + c \).
- **Linear brackets:** \( \int (ax + b)^n\,dx = \dfrac{(ax + b)^{n+1}}{a(n + 1)} + c \). \( \int (2x + 1)^3\,dx = \dfrac{(2x + 1)^4}{8} + c \).

## Integrating trigonometric functions
- \( \int \cos x\,dx = \sin x + c \); \( \int \sin x\,dx = -\cos x + c \); \( \int \sec^2 x\,dx = \tan x + c \).
- \( \int \cos ax\,dx = \dfrac{1}{a}\sin ax + c \); \( \int \sin ax\,dx = -\dfrac{1}{a}\cos ax + c \).
  - **Example:** \( \int \sin 2x\,dx = -\tfrac12\cos 2x + c \); \( \int 3\cos 3x\,dx = \sin 3x + c \).

## Finding the constant
- If a point on the curve (or a starting value) is given, use it to find c.
- **Example:** the gradient of a curve is \( \dfrac{dy}{dx} = 4x - 3 \) and the curve passes through (2, 5). Find its equation.
  - **Solution:** \( y = 2x^2 - 3x + c \); \( 5 = 8 - 6 + c \Rightarrow c = 3 \)
  - **Answer:** \( y = 2x^2 - 3x + 3 \)
- **Motion backwards:** \( v = \int a\,dt \), \( s = \int v\,dt \); use the initial velocity or position to find c.

## Definite integrals
- **Formula:** \( \int_a^b f(x)\,dx = \left[F(x)\right]_a^b = F(b) - F(a) \), where F is the integral of f. No + c needed (it cancels).
- **Example:** \( \int_1^3 (2x + 1)\,dx = \left[x^2 + x\right]_1^3 = (9 + 3) - (1 + 1) = 10 \).
- **Example:** \( \int_0^{\pi/2}\cos x\,dx = \left[\sin x\right]_0^{\pi/2} = 1 - 0 = 1 \).
- **Properties:** \( \int_a^a f\,dx = 0 \); \( \int_b^a f\,dx = -\int_a^b f\,dx \); \( \int_a^b f + \int_b^c f = \int_a^c f \).

## Area under a curve
- **The area between the curve y = f(x), the x-axis and the lines x = a and x = b is** \( \int_a^b y\,dx \).
- **Example:** find the area enclosed by \( y = x^2 \), the x-axis, x = 1 and x = 3.
  - **Formula:** \( A = \int_a^b y\,dx \)
  - **Solution:** \( \left[\dfrac{x^3}{3}\right]_1^3 = 9 - \tfrac13 \)
  - **Answer:** \( 8\tfrac23 \) square units
- **Below the x-axis** the integral comes out **negative** — take its **absolute value** for the area. If the curve crosses the axis, **split at the root** and add the absolute values.
  - **Example:** area between \( y = x^2 - 4 \) and the x-axis: roots ±2; \( \int_{-2}^{2}(x^2 - 4)\,dx = \left[\tfrac{x^3}{3} - 4x\right]_{-2}^{2} = -\tfrac{32}{3} \), so the area is \( \tfrac{32}{3} = 10\tfrac23 \) square units.
- **Between two curves:** \( \int_a^b (\text{upper} - \text{lower})\,dx \), with a and b where the curves meet. Area between \( y = x \) and \( y = x^2 \) (meeting at 0 and 1): \( \int_0^1 (x - x^2)\,dx = \tfrac12 - \tfrac13 = \tfrac16 \).
- **Area between the curve and the y-axis:** \( \int x\,dy \).
- **Volume of revolution** (about the x-axis): \( V = \pi\int_a^b y^2\,dx \).

## Past questions, step by step
- JAMB 2008: Evaluate \( \int_1^2 (6x^2 - 2x)\,dx \).
  - **Formula:** \( \int x^n\,dx = \dfrac{x^{n+1}}{n + 1} \); then [top] − [bottom]
  - **Solution:** \( \int (6x^2 - 2x)\,dx = 2x^3 - x^2 \); at 2: \( 16 - 4 = 12 \); at 1: \( 2 - 1 = 1 \); \( 12 - 1 = 11 \)
  - **Answer:** 11
- JAMB 1996: Evaluate \( \int_0^{\pi/2} \sin 2x\,dx \).
  - **Formula:** \( \int \sin ax\,dx = -\tfrac1a\cos ax \)
  - **Solution:** \( \left[-\tfrac12\cos 2x\right]_0^{\pi/2} \); at \( \tfrac{\pi}{2} \): \( -\tfrac12\cos\pi = \tfrac12 \); at 0: \( -\tfrac12\cos 0 = -\tfrac12 \); \( \tfrac12 - \left(-\tfrac12\right) = 1 \)
  - **Answer:** 1
- JAMB 1995: \( \dfrac{dy}{dx} = 4x - 3 \) and y = 5 when x = 2. Find y.
  - **Solution:** \( y = 2x^2 - 3x + c \); \( 5 = 8 - 6 + c \Rightarrow c = 3 \)
  - **Answer:** \( y = 2x^2 - 3x + 3 \)
- JAMB 1996: Find the area enclosed by \( y = x^2 - x + 3 \) and y = 3.
  - **Solution:** meet where \( x^2 - x + 3 = 3 \Rightarrow x(x - 1) = 0 \): x = 0 and 1; the line is on top, so area \( = \int_0^1 \left[3 - (x^2 - x + 3)\right]dx = \int_0^1 (x - x^2)\,dx \); \( = \tfrac12 - \tfrac13 = \tfrac16 \)
  - **Answer:** \( \tfrac16 \) square unit

## Common traps
- **Add one to the power, then divide by the new power** — \( \int x^{-2}dx = \dfrac{x^{-1}}{-1} = -\dfrac1x \).
- Never forget **+ c** for an indefinite integral.
- \( \int \sin x\,dx = -\cos x \) (minus sign), \( \int \cos x\,dx = \sin x \).
- **Upper limit minus lower limit**, in that order.
- Areas below the axis come out negative — **split at the roots** and use absolute values.
- \( \int (x + 2)^2 dx \) is not \( \tfrac{(x + 2)^3}{3} \) when the inside isn't linear — expand when unsure; for linear insides divide by a.

## Quick revision
- Power rule for integration; term-by-term; expand or divide first.
- Integrals of sin, cos, sec², 1/x, eˣ.
- Finding c from a point.
- Definite integrals \( F(b) - F(a) \).
- Area under a curve, below the axis, between curves; volume of revolution.

=== Easy ways to remember ===
## In one minute
- **Up one, divide by the new power, + c.**
- **Area = ∫ y dx from a to b.**
- **Top limit minus bottom limit.**

=== Step: Indefinite integrals ===
## Reverse power rule 🧠 "Raise and divide"
- \( \int x^n dx = \dfrac{x^{n+1}}{n + 1} + c \): \( \int 6x^2 dx = 2x^3 + c \).
- Constants: \( \int 5\,dx = 5x + c \).
- Turn roots and fractions into powers first: \( \int x^{-2}dx = -\tfrac1x + c \).
- Expand brackets before integrating: \( (x + 2)^2 = x^2 + 4x + 4 \).
- Find c from a point: gradient 4x − 3 through (2, 5) → \( y = 2x^2 - 3x + 3 \).

=== Step: Trig integrals and definite integrals ===
## Limits 🧠 "Integrate, put in the top, take away the bottom"
- \( \int \cos x = \sin x \); \( \int \sin x = -\cos x \); \( \int \sin 2x = -\tfrac12\cos 2x \).
- \( \int_1^3 (2x + 1)dx = [x^2 + x]_1^3 = 12 - 2 = 10 \).
- No + c in definite integrals.
- Swapping the limits changes the sign.

=== Step: Area under a curve ===
## Areas 🧠 "Below the line comes out negative — take the size"
- \( A = \int_a^b y\,dx \): under \( y = x^2 \) from 1 to 3 → \( 8\tfrac23 \).
- Curve crossing the axis: split at the roots, add the sizes.
- Between curves: ∫ (top − bottom); y = x and y = x² → \( \tfrac16 \).
- Volume of revolution: \( \pi\int y^2 dx \).

## Quick summary
- Integration as anti-differentiation.
- Trig and definite integrals.
- Areas under and between curves.

## Quick revision: memory hooks
- 🧠 **"Add one to the power, divide by the new power"** — the reverse of differentiating.
- 🧠 **"Don't forget + c"** for indefinite integrals; use a given point to find c.
- 🧠 **Definite integral: "top minus bottom"** — [value at the upper limit] − [value at the lower limit]; no + c needed.
- 🧠 **Trig reverse cycle:** \( \int \cos x = \sin x \), \( \int \sin x = -\cos x \), \( \int \sec^2 x = \tan x \).
- 🧠 **Area between curves: "upper minus lower", between where they meet.**
"""

N['Representation of data'] = r"""
## Types of data
- **Qualitative (categorical)** data are descriptions (colour, tribe, favourite subject); **quantitative** data are numbers.
- **Discrete** data take separate values that can be counted (number of children: 0, 1, 2); **continuous** data are measured and can take any value in a range (height, mass, time).
- **Raw data** are figures as collected; arranging them in order gives an **array**.

## Frequency distribution tables
- A **frequency table** shows each value (or class) and its **frequency** (how many times it occurs), usually built with **tally marks** (groups of five: four strokes and a cross stroke).
- **Grouped frequency table** for large or continuous data: data are put in **classes** (class intervals) such as 10–19, 20–29, ….
  - **Class limits:** the end numbers (10 and 19). **Class boundaries:** halfway between classes (9.5 and 19.5) — they remove the gaps.
  - **Class width (size)** = upper boundary − lower boundary (19.5 − 9.5 = 10).
  - **Class mark (mid-point)** = \( \tfrac12 \)(lower limit + upper limit) = \( \tfrac12(10 + 19) = 14.5 \).
- **Relative frequency** = frequency ÷ total frequency; it can be shown as a percentage.
- **Cumulative frequency** is the running total of frequencies (see measures of location).

## Bar charts
- A **bar chart** shows each category as a bar whose **height (or length) is proportional to the frequency**. Bars have **equal widths** and **gaps between them**; it suits **discrete or categorical** data.
- **Component (compound) bar charts** split each bar into parts.
- A **frequency polygon** joins the tops of bars (or the mid-points of histogram bars) with straight lines.

## Histograms
- A **histogram** displays **continuous grouped data**: bars drawn on the **class boundaries**, with **no gaps** between them.
- For **equal class widths**, the **height is the frequency**. For **unequal widths**, the **area** of each bar is proportional to the frequency, so the height is the **frequency density** = \( \dfrac{\text{frequency}}{\text{class width}} \).
- **Example:** a class 20–40 (width 20) with frequency 30 has height (frequency density) 30 ÷ 20 = 1.5.
- The **modal class** is the class with the tallest bar (equal widths); the mode can be estimated from the histogram by drawing two crossing lines from the corners of the tallest bar to the adjacent bars.
- **Differences from a bar chart:** histogram → continuous data, no gaps, area matters; bar chart → discrete or categorical data, gaps, height matters.

## Pie charts
- A **pie chart** shows how a **whole is shared**: each sector's angle is proportional to its frequency.
- **Formula:** \( \text{Sector angle} = \dfrac{\text{frequency}}{\text{total frequency}} \times 360^\circ \)
- **Example:** a family spends ₦60 000 a month: food ₦24 000, rent ₦15 000, transport ₦9 000, others ₦12 000. Find the angle for each.
  - **Solution:** food \( \tfrac{24}{60} \times 360 = 144^\circ \); rent \( \tfrac{15}{60} \times 360 = 90^\circ \); transport \( 54^\circ \); others \( 72^\circ \).
  - **Answer:** 144°, 90°, 54°, 72° (total 360° ✓).
- **Reading back:** if the sector for rent is 90° and the total is ₦60 000, rent = \( \tfrac{90}{360} \times 60\,000 = ₦15\,000 \).
- **Finding the total from one sector:** if 72° represents 12 students, the whole 360° represents \( \tfrac{360}{72} \times 12 = 60 \) students.
- **Percentages:** a sector of 54° is \( \tfrac{54}{360} \times 100 = 15\% \).

## Other displays
- **Pictograms:** symbols represent a fixed number of items (a key is essential).
- **Line graphs** show changes over time (temperature through the day).
- **Stem-and-leaf plots** keep the actual values: stems are the tens, leaves the units.

## Past questions, step by step
- JAMB 1993: Quantities in the proportions 1, 4, 6, 7 are shown on a pie chart. Find the angle for 7.
  - **Formula:** angle = \( \dfrac{\text{part}}{\text{total}} \times 360° \)
  - **Solution:** total \( = 1 + 4 + 6 + 7 = 18 \); \( \dfrac{7}{18} \times 360° = 7 \times 20° = 140° \)
  - **Answer:** 140°
- JAMB 2020: In a class of 150, the physics sector of a pie chart is 12°. How many offer physics?
  - **Solution:** \( \dfrac{12}{360} \times 150 = \dfrac{150}{30} = 5 \)
  - **Answer:** 5
- JAMB 1984: Production costs are Labour N70, Power N15, Materials N30, Miscellaneous N5. Find the labour angle.
  - **Solution:** total \( = 70 + 15 + 30 + 5 = 120 \); \( \dfrac{70}{120} \times 360° = 70 \times 3° = 210° \)
  - **Answer:** 210°
- JAMB 2020: A cook used 75 g rice, 40 g margarine, 105 g meat and 20 g bread crumbs. Find the meat angle.
  - **Solution:** total \( = 240 \) g; \( \dfrac{105}{240} \times 360° = 105 \times 1.5° = 157.5° \)
  - **Answer:** 157.5°

## Common traps
- **Histogram: no gaps, class boundaries, area for unequal widths; bar chart: gaps.**
- **Sector angle = frequency ÷ total × 360°** — the angles must add up to 360°.
- **Class mark** is the middle of the class (half the sum of the limits).
- Boundaries (9.5, 19.5), not limits (10, 19), give the class width.
- Pictograms need a key; read what one symbol stands for.

## Quick revision
- Qualitative/quantitative; discrete/continuous data.
- Frequency tables, tallies, classes, boundaries, class width, class mark.
- Bar charts; histograms and frequency density; frequency polygons.
- Pie charts: angles from frequencies and back.

=== Easy ways to remember ===
## In one minute
- **Pie angle = part ÷ whole × 360°.**
- **Histogram bars touch; bar-chart bars don't.**
- **Class mark = middle of the class.**

=== Step: Frequency tables ===
## Tables 🧠 "Tally in fives, group in classes"
- Tally marks in fives; frequency = how often.
- Class 10–19: limits 10 and 19, boundaries 9.5 and 19.5, width 10, mark 14.5.
- Discrete: counted; continuous: measured.
- Relative frequency = frequency ÷ total.

=== Step: Bar charts and histograms ===
## Bars 🧠 "Gaps for counts, no gaps for measurements"
- Bar chart: categories or discrete values, equal-width bars with gaps.
- Histogram: continuous classes on boundaries, bars touching.
- Unequal widths: height = frequency ÷ width (frequency density).
- Frequency polygon: join the mid-points of the bar tops.

=== Step: Pie charts ===
## Pie charts 🧠 "Out of 360 instead of out of 100"
- Angle = frequency ÷ total × 360°: food ₦24 000 of ₦60 000 → 144°.
- Value from an angle: angle ÷ 360 × total.
- Total from one sector: 72° for 12 → 60 in all.
- Angles must add to 360°.

## Quick summary
- Frequency tables and classes.
- Bar charts and histograms.
- Pie charts.

## Quick revision: memory hooks
- 🧠 **"360 over the total" = degrees for one item**; then multiply each frequency by it.
- 🧠 **"Angles share like the frequencies":** ratio of angles = ratio of quantities.
- 🧠 **Histogram "area is frequency":** height = frequency ÷ class width when widths differ.
- 🧠 **Class boundaries "step half the gap":** 10–19, 20–29 → 9.5–19.5, 19.5–29.5.
- 🧠 **Ogive "cumulative, plotted at the upper boundary".**
"""

N['Measures of Location'] = r"""
## The mean
- The **mean** (arithmetic average) is the **sum of the values divided by the number of values**: \( \bar x = \dfrac{\sum x}{n} \).
- **Example:** the mean of 4, 7, 9, 10, 15 is \( \dfrac{45}{5} = 9 \).
- **From a frequency table:** \( \bar x = \dfrac{\sum fx}{\sum f} \).
  - **Example:** scores x = 1, 2, 3, 4, 5 with frequencies f = 2, 5, 8, 3, 2. **Solution:** \( \sum fx = 2 + 10 + 24 + 12 + 10 = 58 \); \( \sum f = 20 \). **Answer:** \( \bar x = 2.9 \).
- **Grouped data:** use the **class marks** (mid-points) as x: \( \bar x = \dfrac{\sum fx}{\sum f} \) (an estimate).
- **Assumed mean method:** \( \bar x = A + \dfrac{\sum fd}{\sum f} \) where d = x − A (A is a guessed mean); it keeps the numbers small.
- **Combined means:** if 10 boys average 60 and 15 girls average 70, the class mean is \( \dfrac{600 + 1050}{25} = 66 \).
- **Missing value:** if the mean of 5, 8, x, 12 is 9, then \( 5 + 8 + x + 12 = 36 \Rightarrow x = 11 \).
- **Changing data:** adding k to every value adds k to the mean; multiplying every value by k multiplies the mean by k.

## The median
- The **median** is the **middle value** when the data are **arranged in order**.
- For n values, the median is the \( \left(\dfrac{n + 1}{2}\right)^{\text{th}} \) value. **If n is even, it is the mean of the two middle values.**
- **Example:** median of 7, 3, 9, 4, 12: in order 3, 4, 7, 9, 12 → **7**. Median of 3, 4, 7, 9, 12, 15 → \( \tfrac{7 + 9}{2} = 8 \).
- **From a frequency table:** find the position \( \tfrac{\sum f + 1}{2} \) and count along the cumulative frequency. In the table above (n = 20), the median is the mean of the 10th and 11th values; cumulative frequencies 2, 7, 15, … → both are 3, so the **median is 3**.
- **Grouped data (formula):** \( \text{Median} = L + \left(\dfrac{\tfrac N2 - F}{f_m}\right) \times c \), where L = lower class boundary of the median class, N = total frequency, F = cumulative frequency before the median class, \( f_m \) = frequency of the median class, c = class width.

## The mode
- The **mode** is the **most frequent value**. A set can have one mode, two (**bimodal**) or none.
- **Example:** mode of 2, 3, 3, 5, 7, 3, 5 is **3**.
- **From a frequency table:** the value with the **highest frequency** (in the table above, 3, with frequency 8).
- **Grouped data:** the **modal class** has the highest frequency; the mode is estimated by \( \text{Mode} = L + \left(\dfrac{\Delta_1}{\Delta_1 + \Delta_2}\right) \times c \), where \( \Delta_1 \) = modal frequency − frequency before, \( \Delta_2 \) = modal frequency − frequency after.

## Cumulative frequency and quartiles
- **Cumulative frequency** is the running total of the frequencies up to each value or class.
- An **ogive (cumulative frequency curve)** plots cumulative frequency against the **upper class boundaries**; it is an S-shaped curve.
- **From the ogive** (N = total frequency):
  - **Median** at \( \tfrac{N}{2} \);
  - **lower quartile** \( Q_1 \) at \( \tfrac{N}{4} \); **upper quartile** \( Q_3 \) at \( \tfrac{3N}{4} \);
  - **interquartile range** = \( Q_3 - Q_1 \); **semi-interquartile range** = \( \tfrac12(Q_3 - Q_1) \);
  - **percentiles:** the 90th percentile is at \( \tfrac{90}{100}N \).
- **"How many scored less than 50?"** — read up from 50 to the curve and across to the cumulative frequency axis.
- **Ungrouped quartiles:** for ordered data, \( Q_1 \) is the median of the lower half and \( Q_3 \) the median of the upper half.

## Choosing an average
- **Mean:** uses every value but is pulled by **extreme values (outliers)**.
- **Median:** not affected by extreme values — best for skewed data such as salaries.
- **Mode:** the only average for **categorical** data (most popular shoe size or colour).

## Past questions, step by step
- JAMB 2020: The mean age of some students is 15. When a 45-year-old teacher is added, the mean becomes 18. How many students?
  - **Formula:** total = mean × number
  - **Solution:** students' total \( = 15n \); with the teacher: \( 15n + 45 = 18(n + 1) \); \( 15n + 45 = 18n + 18 \); \( 3n = 27 \Rightarrow n = 9 \)
  - **Answer:** 9 students
- JAMB 2020: Find the median of 89, 141, 130, 161, 120, 131, 131, 100, 108, 119.
  - **Solution:** in order: 89, 100, 108, 119, **120, 130**, 131, 131, 141, 161; 10 numbers → the middle two are the 5th and 6th; \( \dfrac{120 + 130}{2} = 125 \)
  - **Answer:** 125
- JAMB 1996: Scores 4, 7, 8, 11, 13, 8 have frequencies 3, 5, 2, 7, 2, 1. Find the mean.
  - **Formula:** \( \bar x = \dfrac{\sum fx}{\sum f} \)
  - **Solution:** \( \sum f = 20 \); \( \sum fx = 12 + 35 + 16 + 77 + 26 + 8 = 174 \); \( \bar x = 174 \div 20 = 8.7 \)
  - **Answer:** 8.7
- JAMB 2016: Find the mean of 2 − t, 4 + t, 3 − 2t, 2 + t and t − 1.
  - **Solution:** numbers: \( 2 + 4 + 3 + 2 - 1 = 10 \); t-terms: \( -t + t - 2t + t + t = 0 \); \( 10 \div 5 = 2 \)
  - **Answer:** 2

## Common traps
- **Arrange the data in order** before finding the median.
- For an even number of values, the median is the **average of the two middle values**.
- **Mean from a table is Σfx ÷ Σf**, not Σx ÷ n.
- Grouped data use **class marks** for the mean and **upper boundaries** for the ogive.
- The mode is the **value** with the highest frequency, not the frequency itself.

## Quick revision
- Mean \( \dfrac{\sum x}{n} \), \( \dfrac{\sum fx}{\sum f} \), assumed mean, combined means.
- Median: middle value; position \( \tfrac{n + 1}{2} \); grouped formula.
- Mode: most frequent; modal class; grouped formula.
- Cumulative frequency, ogive, quartiles, interquartile range, percentiles.

=== Easy ways to remember ===
## In one minute
- **Mean = total ÷ how many; median = middle; mode = most.**
- **Order first for the median.**
- **Ogive: N/4, N/2, 3N/4 give Q1, median, Q3.**

=== Step: The mean ===
## Mean 🧠 "Add them up, share them out"
- \( \bar x = \tfrac{\sum x}{n} \): 4, 7, 9, 10, 15 → 9.
- Frequency table: \( \tfrac{\sum fx}{\sum f} \) → 58 ÷ 20 = 2.9.
- Grouped: use the class marks.
- Missing value: total = mean × number.
- Combined mean: add the totals, divide by everyone.

=== Step: Median and mode ===
## Middle and most 🧠 "Median is the middle of the road; mode is the most"
- Order the data; the median is the \( \tfrac{n + 1}{2} \)th value.
- Even count: average the two middle values (3, 4, 7, 9, 12, 15 → 8).
- Mode: most frequent value (can be bimodal).
- Median resists outliers; mode works for categories.

=== Step: Cumulative frequency ===
## Ogives 🧠 "Quarter, half, three-quarters up the curve"
- Running totals; plot against **upper class boundaries**.
- Median at N/2; \( Q_1 \) at N/4; \( Q_3 \) at 3N/4.
- Interquartile range \( Q_3 - Q_1 \); semi-interquartile range half of it.
- "Less than 50": read up from 50 and across.

## Quick summary
- Mean in all its forms.
- Median and mode.
- Cumulative frequency, quartiles and percentiles.

## Quick revision: memory hooks
- 🧠 **"Mean is fair sharing":** total ÷ number. **Total = mean × number** is the key to "a number is added/removed" questions.
- 🧠 **"Median is the middle — after you sort."** Position \( \tfrac{n + 1}{2} \); with an even count, average the middle two.
- 🧠 **"Mode is the most" (MOde = MOst often).**
- 🧠 **Frequency table: "multiply across, add down, divide":** \( \tfrac{\sum fx}{\sum f} \).
- 🧠 **Assumed mean saves work:** \( \bar x = A + \tfrac{\sum fd}{\sum f} \).
"""

N['Measures of Dispersion'] = r"""
## What dispersion is
- **Dispersion (spread)** measures how **spread out** the values are around the average. Two sets can have the **same mean** but different spreads: 49, 50, 51 and 0, 50, 100 both have mean 50.
- A **small** measure of dispersion means the values are **close together (consistent)**; a large one means they are scattered.

## Range
- **Range = highest value − lowest value.**
- **Example:** range of 12, 5, 19, 8, 3 = 19 − 3 = **16**.
- **Grouped data:** upper boundary of the last class − lower boundary of the first class (or difference of the extreme class marks).
- It is easy to find but depends only on the **two extreme values** — one outlier changes it greatly.
- **Interquartile range** \( Q_3 - Q_1 \) gives the spread of the middle half and ignores extremes.

## Mean deviation
- The **mean deviation** is the **average distance of the values from the mean**, ignoring signs:
- **Formula:** \( \text{MD} = \dfrac{\sum |x - \bar x|}{n} \), or \( \dfrac{\sum f|x - \bar x|}{\sum f} \) for a frequency table.
- **Example:** find the mean deviation of 2, 4, 6, 8, 10.
  - **Given:** \( \bar x = 6 \); deviations |x − 6| = 4, 2, 0, 2, 4.
  - **Solution:** \( \dfrac{4 + 2 + 0 + 2 + 4}{5} = \dfrac{12}{5} \)
  - **Answer:** 2.4
- The deviations without absolute values always add to zero, which is why the signs are ignored (or the deviations squared).

## Variance and standard deviation
- **Variance** is the **mean of the squared deviations** from the mean:
  - **Formula:** \( \sigma^2 = \dfrac{\sum (x - \bar x)^2}{n} \) or, for a frequency table, \( \sigma^2 = \dfrac{\sum f(x - \bar x)^2}{\sum f} \).
- **Standard deviation** is the **square root of the variance**: \( \sigma = \sqrt{\dfrac{\sum (x - \bar x)^2}{n}} \).
- **Shortcut formula:** \( \sigma^2 = \dfrac{\sum x^2}{n} - \bar x^2 \) (mean of the squares minus the square of the mean); with frequencies \( \sigma^2 = \dfrac{\sum fx^2}{\sum f} - \left(\dfrac{\sum fx}{\sum f}\right)^2 \).
- **Example:** find the variance and standard deviation of 2, 4, 6, 8, 10.
  - **Given:** \( \bar x = 6 \); \( (x - \bar x)^2 = 16, 4, 0, 4, 16 \).
  - **Solution:** \( \sigma^2 = \dfrac{40}{5} = 8 \); \( \sigma = \sqrt8 = 2\sqrt2 \)
  - **Answer:** variance 8; standard deviation ≈ 2.83
  - **Check with the shortcut:** \( \sum x^2 = 4 + 16 + 36 + 64 + 100 = 220 \); \( \tfrac{220}{5} - 36 = 44 - 36 = 8 \) ✓.
- **Example (frequency table):** x = 1, 2, 3 with f = 2, 5, 3: \( \sum f = 10 \), \( \sum fx = 2 + 10 + 9 = 21 \), \( \bar x = 2.1 \); \( \sum fx^2 = 2 + 20 + 27 = 49 \); \( \sigma^2 = 4.9 - 4.41 = 0.49 \); **σ = 0.7**.
- **Grouped data:** use the class marks as x.
- **Coding:** adding a constant k to every value leaves the variance and standard deviation **unchanged**; multiplying every value by k multiplies the **standard deviation by |k|** and the **variance by \( k^2 \)**.
- **Coefficient of variation** = \( \dfrac{\sigma}{\bar x} \times 100\% \) compares the spread of sets with different means.

## Interpreting dispersion
- Of two classes with the same mean mark, the one with the **smaller standard deviation** performed **more consistently**.
- In a roughly symmetrical (normal) distribution, about **68%** of values lie within one standard deviation of the mean and about **95%** within two.

## Past questions, step by step
- JAMB 2008: Find the mean deviation of 2, 4, 5 and 9.
  - **Formula:** \( \text{M.D.} = \dfrac{\sum |x - \bar x|}{n} \)
  - **Solution:** mean \( = 20 \div 4 = 5 \); distances: 3, 1, 0, 4; \( (3 + 1 + 0 + 4) \div 4 = 2 \)
  - **Answer:** 2
- JAMB 2003: The mean of 3, 6, 4, x and 7 is 5. Find the standard deviation.
  - **Solution:** \( 3 + 6 + 4 + x + 7 = 25 \Rightarrow x = 5 \); deviations from 5: −2, 1, −1, 0, 2; squares: 4, 1, 1, 0, 4 → 10; variance \( = 10 \div 5 = 2 \); SD \( = \sqrt2 \)
  - **Answer:** \( \sqrt2 \)
- JAMB 1996: The standard deviation of 2t, 3t, 4t, 5t and 6t is \( \sqrt2 \). Find t.
  - **Solution:** mean = 4t; deviations: −2t, −t, 0, t, 2t; squares add to \( 10t^2 \); variance \( = 2t^2 \); SD \( = t\sqrt2 = \sqrt2 \Rightarrow t = 1 \)
  - **Answer:** t = 1

## Common traps
- **Standard deviation is the square root of the variance** — don't stop at the variance when σ is asked.
- In the shortcut, it's \( \dfrac{\sum x^2}{n} - \bar x^2 \), not \( \dfrac{(\sum x)^2}{n} \).
- Mean deviation uses **absolute values** (no negatives).
- Adding a constant changes the mean but **not** the spread.
- Use **class marks** for grouped data.

## Quick revision
- Range and interquartile range.
- Mean deviation \( \dfrac{\sum |x - \bar x|}{n} \).
- Variance \( \dfrac{\sum (x - \bar x)^2}{n} = \dfrac{\sum x^2}{n} - \bar x^2 \); standard deviation its square root.
- Frequency-table versions; effect of adding or multiplying by a constant; coefficient of variation.

=== Easy ways to remember ===
## In one minute
- **Range = biggest − smallest.**
- **Variance = average squared distance from the mean; SD = its square root.**
- **Shortcut: mean of the squares minus square of the mean.**

=== Step: Range and mean deviation ===
## Simple spreads 🧠 "Range uses the ends; mean deviation uses everyone"
- Range: 12, 5, 19, 8, 3 → 16.
- Mean deviation: \( \dfrac{\sum |x - \bar x|}{n} \); 2, 4, 6, 8, 10 → 2.4.
- Deviations with signs always add to zero.
- Interquartile range ignores extreme values.

=== Step: Variance and standard deviation ===
## SD 🧠 "Subtract, square, average, square-root"
- \( \sigma^2 = \dfrac{\sum (x - \bar x)^2}{n} \); 2, 4, 6, 8, 10 → variance 8, SD \( 2\sqrt2 \).
- Shortcut: \( \dfrac{\sum x^2}{n} - \bar x^2 \) (220 ÷ 5 − 36 = 8).
- Table: \( \dfrac{\sum fx^2}{\sum f} - \bar x^2 \): example gives σ = 0.7.
- Grouped: class marks for x.

=== Step: Using dispersion ===
## Meaning 🧠 "Small SD, steady scores"
- Same mean, smaller SD → more consistent.
- Add k to all values: mean + k, SD unchanged.
- Multiply all values by k: SD × k, variance × k².
- Coefficient of variation \( \tfrac{\sigma}{\bar x} \times 100\% \) compares different sets.

## Quick summary
- Range and mean deviation.
- Variance and standard deviation.
- Interpreting and transforming spread.

## Quick revision: memory hooks
- 🧠 **"Range = roof minus floor"** (highest − lowest).
- 🧠 **Variance "mean of the squares minus the square of the mean":** \( \tfrac{\sum x^2}{n} - \bar x^2 \).
- 🧠 **"SD is the square root of variance"** — same units as the data.
- 🧠 **Mean deviation "ignores the signs"** (absolute distances); variance "squares the signs away".
- 🧠 **"Adding shifts, multiplying stretches":** adding k changes nothing in spread; multiplying by k multiplies SD by k.
"""

N['Permutation and Combination'] = r"""
## Counting principles
- **Multiplication principle:** if one task can be done in m ways and a second in n ways, both can be done in **m × n** ways. Three shirts and four trousers make 3 × 4 = 12 outfits.
- **Addition principle:** if a task can be done **either** in m ways **or** in n ways (not both), there are **m + n** ways.
- **Factorial:** \( n! = n \times (n - 1) \times \dots \times 2 \times 1 \); \( 5! = 120 \); \( 0! = 1 \) by definition. Simplify by cancelling: \( \dfrac{8!}{6!} = 8 \times 7 = 56 \).

## Permutations (order matters)
- A **permutation** is an **arrangement** — **order matters** (ABC ≠ BAC).
- **n different objects arranged in a line:** \( n! \) ways. The letters of "MATHS" can be arranged in 5! = 120 ways.
- **r objects chosen and arranged from n:** \( ^nP_r = \dfrac{n!}{(n - r)!} \).
  - **Example:** in how many ways can a president, secretary and treasurer be chosen from 10 students?
  - **Formula:** \( ^{10}P_3 = \dfrac{10!}{7!} \)
  - **Solution:** \( 10 \times 9 \times 8 \)
  - **Answer:** 720 ways
- **Arrangements with repeated objects:** \( \dfrac{n!}{p!\,q!\,r!\dots} \) where p, q, r are the numbers of identical objects.
  - **Example:** arrangements of the letters of "ADDED" (A once, D three times, E once): \( \dfrac{5!}{3!} = 20 \).
  - "STATISTICS" (S 3, T 3, I 2, A 1, C 1): \( \dfrac{10!}{3!\,3!\,2!} = 50\,400 \).
  - "MISSISSIPPI": \( \dfrac{11!}{4!\,4!\,2!} = 34\,650 \).
- **Circular arrangements:** n different objects round a circle can be arranged in **\( (n - 1)! \)** ways (fix one and arrange the rest). Six people round a table: 5! = 120 ways. If clockwise and anticlockwise are the same (a necklace or a key ring), \( \dfrac{(n - 1)!}{2} \).
- **Restrictions:**
  - **Objects that must be together:** treat them as **one block**, arrange, then arrange inside the block. Arrangements of 5 books with 2 particular ones together: 4! × 2! = 48.
  - **Fixed positions:** place the restricted items first. Arrangements of "EQUATION" (8 letters) beginning with E: 7! = 5 040.
  - **Numbers from digits:** how many 3-digit numbers from 1, 2, 3, 4, 5 without repetition? 5 × 4 × 3 = 60; even ones (ending in 2 or 4): 2 × 4 × 3 = 24.
  - **With repetition allowed:** each place has all choices: 3-digit codes from 5 digits = \( 5^3 = 125 \).

## Combinations (order doesn't matter)
- A **combination** is a **selection** — **order does not matter** (a committee, a team, a hand of cards).
- **Formula:** \( ^nC_r = \binom{n}{r} = \dfrac{n!}{r!\,(n - r)!} \).
- **Example:** in how many ways can a committee of 3 be chosen from 10 students?
  - **Solution:** \( ^{10}C_3 = \dfrac{10 \times 9 \times 8}{3 \times 2 \times 1} \)
  - **Answer:** 120 ways
- **Relationship:** \( ^nP_r = r! \times {^nC_r} \) — each selection of r can be arranged in r! ways (720 = 6 × 120).
- **Useful facts:** \( ^nC_0 = ^nC_n = 1 \); \( ^nC_1 = n \); \( ^nC_r = {^nC_{n-r}} \) (choosing 3 to take = choosing 7 to leave).
- **Mixed selections — multiply:** a committee of 2 men and 3 women from 5 men and 6 women: \( ^5C_2 \times {^6C_3} = 10 \times 20 = 200 \).
- **"At least" problems:** add the separate cases, or use **total − none**. Committees of 4 from 6 boys and 4 girls with at least one girl: \( ^{10}C_4 - {^6C_4} = 210 - 15 = 195 \).
- **Handshakes / lines through points:** if everyone shakes hands once among n people, there are \( ^nC_2 = \dfrac{n(n - 1)}{2} \) handshakes (10 people → 45).

## Permutation or combination?
- **Arrange, order, line up, positions, ranks, codes, words, numbers → permutation.**
- **Choose, select, committee, team, group, hand → combination.**

## Past questions, step by step
- JAMB 2013: In how many ways can 3 seats be occupied if 5 people are willing to sit?
  - **Formula (order matters):** \( ^nP_r = \dfrac{n!}{(n - r)!} \)
  - **Solution:** \( ^5P_3 = 5 \times 4 \times 3 = 60 \)
  - **Answer:** 60
- JAMB 1996: How many committees of 2 men and 1 woman can be formed from 4 men and 3 women?
  - **Formula (order does not matter):** \( ^nC_r = \dfrac{n!}{r!(n - r)!} \); "and" → multiply
  - **Solution:** men: \( ^4C_2 = 6 \); women: \( ^3C_1 = 3 \); \( 6 \times 3 = 18 \)
  - **Answer:** 18
- JAMB 1996: A delegation of 3 is chosen from 5 men and 3 women, with at least one man and one woman. How many ways?
  - **Method:** all choices minus the ones that break the rule.
  - **Solution:** all: \( ^8C_3 = 56 \); all men: \( ^5C_3 = 10 \); all women: \( ^3C_3 = 1 \); \( 56 - 10 - 1 = 45 \)
  - **Answer:** 45
- JAMB 1996: In how many ways can 7 people sit at a circular table?
  - **Formula:** around a circle, (n − 1)!
  - **Solution:** \( 6! = 720 \)
  - **Answer:** 720

## Common traps
- **0! = 1.**
- Circular arrangements: **(n − 1)!**, not n!.
- Repeated letters: **divide** by the factorial of each repeat.
- A committee has no order: use C, not P.
- "Together" → treat as one block **and** arrange within the block.
- Mixed selections: **multiply** the combinations; separate cases: **add**.

## Quick revision
- Multiplication and addition principles; factorials.
- \( ^nP_r = \dfrac{n!}{(n - r)!} \); n! arrangements; repeated objects \( \dfrac{n!}{p!q!} \); circular (n − 1)!.
- \( ^nC_r = \dfrac{n!}{r!(n - r)!} \); \( ^nP_r = r!\,^nC_r \); mixed and "at least" selections.

=== Easy ways to remember ===
## In one minute
- **Permutation = Position (order matters); Combination = Committee (order doesn't).**
- **Round a table: (n − 1)!.**
- **Repeats: divide by their factorials.**

=== Step: Factorials and the counting principle ===
## Counting 🧠 "And means multiply, or means add"
- 3 shirts and 4 trousers → 12 outfits.
- \( 5! = 120 \), \( 0! = 1 \), \( \tfrac{8!}{6!} = 56 \).
- Repetition allowed: \( 5^3 = 125 \) three-digit codes.
- Fill restricted places first (even numbers: units digit first).

=== Step: Permutations ===
## Arrangements 🧠 "P is for Position"
- \( ^nP_r = \tfrac{n!}{(n - r)!} \): president, secretary, treasurer from 10 → 720.
- n objects in a line: n!; "MATHS" → 120.
- Repeated letters: "ADDED" → \( \tfrac{5!}{3!} = 20 \).
- Circle: (n − 1)!; 6 people → 120.
- Must be together: one block × arrangements inside (4! × 2! = 48).

=== Step: Combinations ===
## Selections 🧠 "C is for Committee"
- \( ^nC_r = \tfrac{n!}{r!(n - r)!} \): 3 from 10 → 120.
- \( ^nP_r = r! \times {^nC_r} \).
- 2 men from 5 and 3 women from 6: 10 × 20 = 200.
- At least one: total − none (210 − 15 = 195).
- Handshakes among n: \( ^nC_2 \) (10 people → 45).

## Quick summary
- Counting principles and factorials.
- Permutations, repeats and circles.
- Combinations and mixed selections.

## Quick revision: memory hooks
- 🧠 **"Permutation = Position (order matters); Combination = Committee (order doesn't)."**
- 🧠 **"AND multiplies, OR adds."**
- 🧠 **"At least one" → total minus none.**
- 🧠 **Repeated letters "divide by their factorials":** EXCELLENCE → \( \dfrac{10!}{4!\,2!\,2!} \).
- 🧠 **"Round tables lose one":** (n − 1)! for a circle.
- 🧠 **Symmetry:** \( ^nC_r = {^nC_{n-r}} \) — \( ^{10}C_8 = {^{10}C_2} = 45 \).
"""

N['Probability'] = r"""
## Basic ideas
- **Probability** measures how likely an event is, on a scale from **0 (impossible)** to **1 (certain)**. It can be written as a fraction, decimal or percentage.
- An **experiment** (trial) has **outcomes**; the set of all possible outcomes is the **sample space** S; an **event** is a set of outcomes.
- **Equally likely outcomes:** \( P(E) = \dfrac{\text{number of favourable outcomes}}{\text{total number of possible outcomes}} = \dfrac{n(E)}{n(S)} \).
- **Complement:** \( P(\text{not } E) = 1 - P(E) \). The probabilities of all outcomes add to 1.
- **Example:** a bag holds 5 red, 3 blue and 2 green balls. P(blue) = \( \tfrac{3}{10} \); P(not red) = \( 1 - \tfrac{5}{10} = \tfrac12 \).

## Experimental probability
- **Experimental (relative frequency) probability** = \( \dfrac{\text{number of times the event happened}}{\text{number of trials}} \).
- **Example:** a die is thrown 60 times and shows 6 twelve times; the experimental probability of a 6 is \( \tfrac{12}{60} = \tfrac15 \) (the theoretical value is \( \tfrac16 \)). More trials bring it closer to the theoretical value.
- **Expected number** = probability × number of trials: in 300 tosses of a fair coin expect \( \tfrac12 \times 300 = 150 \) heads.

## Coins, dice and cards
- **One coin:** S = {H, T}; P(H) = ½. **Two coins:** S = {HH, HT, TH, TT}; P(two heads) = ¼; P(exactly one head) = ½; P(at least one head) = ¾. **Three coins:** 8 outcomes; P(exactly two heads) = ⅜.
- **One die:** S = {1, 2, 3, 4, 5, 6}; P(even) = ½; P(a prime: 2, 3, 5) = ½; P(a number greater than 4) = ⅓.
- **Two dice:** **36 outcomes** (draw a 6 × 6 table of sums). Sum of 7 occurs 6 ways (1+6, 2+5, 3+4, 4+3, 5+2, 6+1): P = \( \tfrac{6}{36} = \tfrac16 \). Sum of 10: (4,6), (5,5), (6,4) → \( \tfrac{3}{36} = \tfrac{1}{12} \). A double: \( \tfrac{6}{36} = \tfrac16 \). Sum of 2 or 12: \( \tfrac{1}{36} \) each.
- **A pack of 52 cards:** 4 suits (hearts, diamonds red; clubs, spades black) of 13 cards each; 4 aces, 4 kings, 12 picture (face) cards. P(an ace) = \( \tfrac{4}{52} = \tfrac{1}{13} \); P(a heart) = ¼; P(a red king) = \( \tfrac{2}{52} = \tfrac{1}{26} \).

## Addition rule (OR)
- **Mutually exclusive events** cannot happen together. Then \( P(A \text{ or } B) = P(A) + P(B) \).
  - **Example:** P(a 2 or a 5 on one die) = \( \tfrac16 + \tfrac16 = \tfrac13 \).
- **Events that can overlap:** \( P(A \cup B) = P(A) + P(B) - P(A \cap B) \).
  - **Example:** a card is drawn: P(king or heart) = \( \tfrac{4}{52} + \tfrac{13}{52} - \tfrac{1}{52} = \tfrac{16}{52} = \tfrac{4}{13} \) (the king of hearts is counted once).

## Multiplication rule (AND)
- **Independent events:** one does not affect the other. Then \( P(A \text{ and } B) = P(A) \times P(B) \).
  - **Example:** P(a head and a 6) when a coin is tossed and a die thrown = \( \tfrac12 \times \tfrac16 = \tfrac{1}{12} \).
  - **Example:** the probabilities that Ade and Bola pass an exam are 0.8 and 0.6. P(both pass) = 0.48; P(neither) = 0.2 × 0.4 = 0.08; P(at least one) = 1 − 0.08 = 0.92; P(exactly one) = 0.8 × 0.4 + 0.2 × 0.6 = 0.44.
- **Dependent events (without replacement):** the second probability changes after the first draw.
  - **Example:** two balls are drawn **without replacement** from a bag of 5 red and 3 blue. P(both red) = \( \tfrac58 \times \tfrac47 = \tfrac{20}{56} = \tfrac{5}{14} \).
  - **With replacement:** \( \tfrac58 \times \tfrac58 = \tfrac{25}{64} \).
  - P(one of each colour, without replacement) = P(RB) + P(BR) = \( \tfrac58 \cdot \tfrac37 + \tfrac38 \cdot \tfrac57 = \tfrac{30}{56} = \tfrac{15}{28} \).
- **Tree diagrams:** **multiply along the branches** (AND), **add the end results** (OR). Each set of branches from a point adds to 1.
- **"At least one" = 1 − P(none).** P(at least one six in two throws) = \( 1 - \left(\tfrac56\right)^2 = \tfrac{11}{36} \).
- **Using combinations:** P(2 red from 5 red and 3 blue when 2 are chosen) = \( \dfrac{^5C_2}{^8C_2} = \dfrac{10}{28} = \dfrac{5}{14} \).

## Past questions, step by step
- JAMB 1996: A student's chance of passing any exam is \( \tfrac23 \). In three exams, what is the probability of passing none?
  - **Formula:** P(not A) = 1 − P(A); independent events multiply
  - **Solution:** P(fail one) \( = 1 - \tfrac23 = \tfrac13 \); \( \left(\tfrac13\right)^3 = \tfrac{1}{27} \)
  - **Answer:** \( \tfrac{1}{27} \)
- JAMB 2019: A number is chosen at random from 21 to 34. Find the probability that it is a multiple of 3.
  - **Solution:** count: 34 − 21 + 1 = 14 numbers; multiples of 3: 21, 24, 27, 30, 33 → 5; \( \tfrac{5}{14} \)
  - **Answer:** \( \tfrac{5}{14} \)
- JAMB 2018: A box has 2 red and 4 blue balls. A ball is drawn and replaced, then a second is drawn. Find P(two reds).
  - **Solution:** P(red) \( = \tfrac26 = \tfrac13 \) both times (replaced); \( \tfrac13 \times \tfrac13 = \tfrac19 \)
  - **Answer:** \( \tfrac19 \)
- JAMB 1991: A crate has 10 Coca-Cola, 8 Fanta and 6 Sprite. Find P(not Coca-Cola).
  - **Solution:** total 24; not Coca-Cola: 8 + 6 = 14; \( \tfrac{14}{24} = \tfrac{7}{12} \)
  - **Answer:** \( \tfrac{7}{12} \)

## Common traps
- **OR → add (if exclusive); AND → multiply (if independent).**
- Overlapping events: **subtract the overlap** once.
- **Without replacement:** reduce the total (and the colour count) for the second draw.
- Two dice give **36** outcomes, not 12; two coins give 4.
- **"At least one" is quickest as 1 − P(none).**
- Probabilities never exceed 1 or go below 0.

## Quick revision
- P(E) = n(E)/n(S); complement 1 − P(E); sample spaces.
- Experimental probability and expected numbers.
- Coins, dice (36 outcomes) and 52 cards.
- Addition rule: exclusive and overlapping events.
- Multiplication rule: independent and dependent (with/without replacement); tree diagrams; at least one.

=== Easy ways to remember ===
## In one minute
- **Favourable ÷ total.**
- **AND multiply, OR add.**
- **At least one = 1 − none.**

=== Step: Simple probability ===
## Basics 🧠 "What you want over all there is"
- \( P(E) = \tfrac{n(E)}{n(S)} \); \( P(\text{not } E) = 1 - P(E) \).
- 5 red, 3 blue, 2 green: P(blue) = \( \tfrac{3}{10} \).
- Experimental probability = times it happened ÷ trials; expected number = P × trials.
- Probability is between 0 and 1.

=== Step: Coins, dice and cards ===
## Sample spaces 🧠 "Two coins 4, two dice 36, a pack 52"
- Two coins: HH, HT, TH, TT → P(at least one head) = ¾.
- Two dice: sum 7 has 6 ways → \( \tfrac16 \); sum 10 → \( \tfrac{1}{12} \).
- Cards: 4 suits × 13; P(ace) = \( \tfrac{1}{13} \); P(heart) = ¼.
- King or heart: \( \tfrac{4 + 13 - 1}{52} = \tfrac{4}{13} \).

=== Step: Combined events ===
## AND and OR 🧠 "Along the branch multiply, down the ends add"
- Independent: P(A and B) = P(A) × P(B): head and six = \( \tfrac{1}{12} \).
- Exclusive: P(A or B) = P(A) + P(B).
- Without replacement: \( \tfrac58 \times \tfrac47 = \tfrac{5}{14} \) for two reds.
- Pass probabilities 0.8 and 0.6: both 0.48, neither 0.08, at least one 0.92.
- At least one six in two throws: \( 1 - (\tfrac56)^2 = \tfrac{11}{36} \).

## Quick summary
- Simple and experimental probability.
- Coins, dice and cards.
- Addition and multiplication rules; tree diagrams.

## Quick revision: memory hooks
- 🧠 **"Wanted over everything":** P = favourable outcomes ÷ all possible outcomes; always between 0 and 1.
- 🧠 **"AND multiplies, OR adds"** (for independent / mutually exclusive events).
- 🧠 **"NOT is one minus":** P(not A) = 1 − P(A); "at least one" = 1 − P(none).
- 🧠 **Overlap "add, then take off the both":** P(A or B) = P(A) + P(B) − P(A and B).
- 🧠 **"Without replacement, the bottom drops":** 5/10 then 4/9.
- 🧠 **Two dice → 36 outcomes; a coin three times → 8.** Count inclusive ranges with b − a + 1.
"""
