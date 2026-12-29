"""Mathematics notes: geometry and trigonometry (Euclidean geometry,
mensuration, loci, coordinate geometry, trigonometry)."""

N = {}

N['Euclidean Geometry'] = r"""
## Angles and lines
- **Types of angle:** acute (< 90°), right (90°), obtuse (between 90° and 180°), straight (180°), reflex (between 180° and 360°).
- **Complementary** angles add to **90°**; **supplementary** angles add to **180°**. The complement of 35° is 55°; its supplement is 145°.
- **Angles on a straight line** add to 180°; **angles at a point** add to 360°.
- **Vertically opposite angles** (formed by two crossing lines) are **equal**.
- **Parallel lines cut by a transversal:**
  - **Corresponding angles are equal** ("F" shape).
  - **Alternate angles are equal** ("Z" shape).
  - **Co-interior (allied) angles add to 180°** ("C/U" shape).

## Triangles
- **Angle sum of a triangle = 180°.**
- **Exterior angle** of a triangle = **sum of the two interior opposite angles**.
- **Types:** scalene (no equal sides), **isosceles** (two equal sides; the **base angles opposite them are equal**), **equilateral** (all sides equal, every angle 60°), right-angled.
- **Pythagoras' theorem** (right-angled triangle): \( c^2 = a^2 + b^2 \), where c is the **hypotenuse** (the side opposite the right angle). Common triples: 3, 4, 5; 5, 12, 13; 8, 15, 17; 7, 24, 25 (and multiples like 6, 8, 10).
- **Congruent triangles** (same shape and size) — tests: **SSS, SAS, ASA (or AAS), RHS**. (AAA and SSA do **not** prove congruence.)
- **Similar triangles** (same shape): corresponding angles equal and **corresponding sides in the same ratio**. If the sides are in ratio k, **areas are in ratio \( k^2 \)** and volumes of similar solids in ratio \( k^3 \).
- **Mid-point theorem:** the line joining the mid-points of two sides of a triangle is **parallel to the third side and half its length**.
- **Intercept theorem:** a line parallel to one side of a triangle divides the other two sides in the same ratio.
- In any triangle, the **longest side is opposite the largest angle**, and the sum of any two sides is greater than the third.

## Quadrilaterals
- **Angle sum = 360°.**
- **Parallelogram:** opposite sides parallel and equal; **opposite angles equal**; **diagonals bisect each other**; consecutive angles add to 180°.
- **Rectangle:** a parallelogram with right angles; **diagonals equal** and bisect each other.
- **Rhombus:** a parallelogram with all sides equal; **diagonals bisect each other at right angles** and bisect the angles.
- **Square:** all sides equal and all angles 90°; diagonals equal, bisect at right angles, at 45° to the sides.
- **Trapezium:** one pair of parallel sides. **Kite:** two pairs of adjacent equal sides; diagonals at right angles, one bisected.

## Polygons
- **Sum of interior angles of an n-sided polygon:** \( (n - 2) \times 180^\circ \) (or \( (2n - 4) \) right angles).
- **Sum of exterior angles of any convex polygon = 360°.**
- **Regular polygon** (all sides and angles equal): each exterior angle \( = \dfrac{360^\circ}{n} \); each interior angle \( = 180^\circ - \dfrac{360^\circ}{n} \).
- **Example:** each interior angle of a regular polygon is 140°. How many sides? **Solution:** exterior = 40°; \( n = \dfrac{360}{40} \). **Answer:** 9 sides (a nonagon).
- **Example:** the sum of the interior angles of a hexagon: \( (6 - 2) \times 180 = 720^\circ \).
- **Names:** pentagon 5, hexagon 6, heptagon 7, octagon 8, nonagon 9, decagon 10, dodecagon 12.
- **Number of diagonals** of an n-gon: \( \dfrac{n(n - 3)}{2} \).

## Circles: parts and angle properties
- **Parts:** centre, radius, diameter (= 2r), chord, arc (minor/major), sector, segment, tangent, circumference.
- **Angle properties:**
  - **The angle at the centre is twice the angle at the circumference** standing on the same arc.
  - **The angle in a semicircle is 90°.**
  - **Angles in the same segment are equal** (angles standing on the same chord, on the same side).
  - **Cyclic quadrilateral** (all four vertices on the circle): **opposite angles add to 180°**, and an **exterior angle equals the interior opposite angle**.
- **Chords:** the **perpendicular from the centre to a chord bisects the chord**; equal chords are equidistant from the centre.
- **Tangents:**
  - A **tangent is perpendicular to the radius** at the point of contact.
  - **Two tangents from an external point are equal** in length.
  - **Alternate segment theorem:** the angle between a tangent and a chord equals the angle in the alternate segment.
- **Intersecting chords:** if chords AB and CD cut at X inside the circle, \( AX \times XB = CX \times XD \). For a secant and a tangent from an external point P: \( PA \times PB = PT^2 \).
- **Example:** in a circle with centre O, angle AOB = 110°. Find angle ACB where C is on the major arc. **Solution:** half the angle at the centre. **Answer:** 55°.
- **Example:** ABCD is cyclic with angle A = 75°. Then angle C = 180° − 75° = **105°**.

## Construction
- With **ruler and compasses only**, you can construct:
  - the **perpendicular bisector** of a line segment (arcs from both ends, join the crossing points);
  - the **bisector of an angle** (arc from the vertex, then equal arcs from where it cuts the arms);
  - angles of **60°** (equilateral triangle), **30°** (bisect 60°), **90°** (perpendicular), **45°** (bisect 90°), and from these 120°, 15°, 75°, 105°, 135°;
  - a **perpendicular from a point to a line**, and a line **parallel** to a given line through a point;
  - triangles from given sides and angles; the **circumcircle** (centre where perpendicular bisectors of the sides meet) and the **incircle** (centre where angle bisectors meet).
- Leave construction arcs visible — they show the method.

## Past questions, step by step
- JAMB 2017: Each interior angle of a regular polygon is double its exterior angle. Find the number of sides.
  - **Formula:** interior + exterior = 180°; exterior = \( \dfrac{360°}{n} \)
  - **Solution:** \( 2e + e = 180° \Rightarrow e = 60° \); \( n = \dfrac{360°}{60°} = 6 \)
  - **Answer:** 6 sides
- JAMB 2019: Each interior angle of a regular polygon is 140°. Find the sum of its interior angles.
  - **Solution:** exterior \( = 180° - 140° = 40° \); \( n = \dfrac{360°}{40°} = 9 \); sum \( = (9 - 2) \times 180° = 1260° \)
  - **Answer:** 1260°
- JAMB 1987: Three angles of a nonagon are equal and the other six add up to 1110°. Find one of the equal angles.
  - **Solution:** sum for 9 sides \( = (9 - 2) \times 180° = 1260° \); the three equal angles \( = 1260° - 1110° = 150° \); one \( = 150° \div 3 = 50° \)
  - **Answer:** 50°
- JAMB 2010: The angles of a quadrilateral are \( (x + 15)° \), \( (2x - 45)° \), \( (x - 30)° \) and \( (x + 10)° \). Find the smallest angle.
  - **Solution:** \( 5x - 50 = 360 \); \( 5x = 410 \Rightarrow x = 82 \); smallest is \( x - 30 = 52 \)
  - **Answer:** 52°

## Common traps
- **Co-interior angles add to 180°; alternate and corresponding are equal.**
- The angle at the centre is **twice**, not half, the angle at the circumference.
- In a cyclic quadrilateral, it's the **opposite** angles that add to 180°.
- Polygon interior sum uses **n − 2**; exterior angles always total 360°.
- **SSA and AAA do not prove congruence.**
- Area ratio of similar figures is the **square** of the length ratio.

## Quick revision
- Angles on lines and at points; parallel-line angles.
- Triangle angle sum, exterior angle, isosceles, Pythagoras, congruence, similarity.
- Quadrilateral properties; polygon angle formulae.
- Circle theorems: centre, semicircle, same segment, cyclic quadrilateral, tangent, alternate segment, intersecting chords.
- Ruler-and-compasses constructions.

=== Easy ways to remember ===
## In one minute
- **F equal, Z equal, C adds to 180.**
- **Centre angle = 2 × circumference angle; semicircle = 90°.**
- **Polygon: (n − 2) × 180° inside; 360° outside.**

=== Step: Lines, angles and triangles ===
## Angle facts 🧠 "Straight 180, point 360, triangle 180"
- Vertically opposite angles are equal.
- Parallel lines: **corresponding (F) and alternate (Z) equal; co-interior (C) add to 180°**.
- Exterior angle of a triangle = sum of the two opposite interior angles.
- Isosceles: base angles equal. Pythagoras \( c^2 = a^2 + b^2 \); 3-4-5, 5-12-13.
- Similar shapes: length ratio k → area ratio \( k^2 \).

=== Step: Polygons and quadrilaterals ===
## Polygons 🧠 "Take two triangles off"
- Interior sum \( (n - 2) \times 180^\circ \): hexagon 720°.
- Exterior angles total 360°; regular polygon exterior \( \tfrac{360}{n} \).
- Interior 140° → exterior 40° → 9 sides.
- Parallelogram: opposite angles equal, diagonals bisect; rhombus: diagonals at 90°.

=== Step: Circle theorems ===
## Circles 🧠 "Centre doubles, semicircle squares, same segment equals, cyclic opposite 180"
- Angle at the centre = 2 × angle at the circumference.
- Angle in a semicircle = 90°; angles in the same segment are equal.
- Cyclic quadrilateral: opposite angles add to 180°; exterior = interior opposite.
- Tangent ⟂ radius; two tangents from a point are equal; alternate segment theorem.
- Intersecting chords: \( AX \cdot XB = CX \cdot XD \).

## Quick summary
- Angles, triangles and parallel lines.
- Quadrilaterals and polygons.
- Circle theorems and constructions.

## Quick revision: memory hooks
- 🧠 **"Exterior angles always make a full turn":** they add up to 360° for **every** polygon → \( n = \tfrac{360}{\text{exterior}} \).
- 🧠 **"Take two, times 180":** sum of interior angles = (n − 2) × 180°.
- 🧠 **Parallel lines — "F, Z and C":** **F**-angles corresponding (equal), **Z**-angles alternate (equal), **C**-angles co-interior (add to 180°).
- 🧠 **Circle theorems:**
  - "Centre is double": the angle at the centre = 2 × the angle at the circumference.
  - "Semicircle sits square": the angle in a semicircle = 90°.
  - "Same segment, same angle".
  - "Cyclic opposites make 180".
  - "Tangent meets radius at 90°".
- 🧠 **Congruent tests:** SSS, SAS, ASA, RHS — "**angle-angle-angle only proves similar**, not congruent".
"""

N['Mensuration'] = r"""
## Plane figures: perimeter and area
- **Square** side a: perimeter 4a, area \( a^2 \). **Rectangle** l × b: perimeter \( 2(l + b) \), area lb.
- **Triangle:** area \( \tfrac12 \times \text{base} \times \text{height} \); with two sides and the included angle, area \( = \tfrac12 ab\sin C \).
- **Hero's formula:** with sides a, b, c and \( s = \tfrac{a + b + c}{2} \), area \( = \sqrt{s(s - a)(s - b)(s - c)} \). For 5, 12, 13: s = 15, area \( = \sqrt{15 \times 10 \times 3 \times 2} = 30 \).
- **Parallelogram:** base × perpendicular height. **Rhombus:** \( \tfrac12 d_1 d_2 \) (half the product of the diagonals).
- **Trapezium:** \( \tfrac12(a + b)h \), where a and b are the parallel sides.
- **Circle** radius r: circumference \( 2\pi r = \pi d \); area \( \pi r^2 \). Use \( \pi = \tfrac{22}{7} \) or 3.142 as told.
- **Example:** find the area of a trapezium with parallel sides 8 cm and 12 cm, 5 cm apart. **Solution:** \( \tfrac12(8 + 12) \times 5 \). **Answer:** 50 cm².

## Arcs, chords, sectors and segments
- **Length of an arc** subtending θ at the centre: \( l = \dfrac{\theta}{360} \times 2\pi r \).
- **Area of a sector:** \( A = \dfrac{\theta}{360} \times \pi r^2 \) (also \( \tfrac12 lr \)).
- **Perimeter of a sector** = arc length + 2r.
- **Chord length:** \( 2r\sin\dfrac{\theta}{2} \); the perpendicular distance from the centre to a chord of length c is \( \sqrt{r^2 - \left(\tfrac c2\right)^2} \).
- **Area of a (minor) segment** = area of sector − area of triangle \( = \dfrac{\theta}{360}\pi r^2 - \tfrac12 r^2 \sin\theta \).
- **Example:** an arc subtends 60° at the centre of a circle of radius 21 cm. Find the arc length and sector area (\( \pi = \tfrac{22}{7} \)).
  - **Formula:** \( l = \dfrac{\theta}{360} \times 2\pi r \), \( A = \dfrac{\theta}{360} \times \pi r^2 \)
  - **Solution:** \( l = \tfrac16 \times 2 \times \tfrac{22}{7} \times 21 = 22 \); \( A = \tfrac16 \times \tfrac{22}{7} \times 441 = 231 \)
  - **Answer:** 22 cm; 231 cm²
- **Forming a cone from a sector:** the **arc length becomes the base circumference** of the cone and the **radius of the sector becomes the slant height**: \( \dfrac{\theta}{360} \times 2\pi R = 2\pi r \Rightarrow r = \dfrac{\theta R}{360} \).

## Solids: surface area and volume
- **Cube** side a: volume \( a^3 \), surface area \( 6a^2 \). **Cuboid** l × b × h: volume lbh, surface area \( 2(lb + bh + lh) \).
- **Prism** (uniform cross-section): volume = area of cross-section × length.
- **Cylinder:** volume \( \pi r^2 h \); curved surface \( 2\pi rh \); total surface \( 2\pi r(r + h) \) (closed); open at one end: \( 2\pi rh + \pi r^2 \).
- **Cone** (slant height \( l = \sqrt{r^2 + h^2} \)): volume \( \tfrac13\pi r^2 h \); curved surface \( \pi rl \); total \( \pi r(r + l) \).
- **Sphere:** volume \( \tfrac43\pi r^3 \); surface area \( 4\pi r^2 \). **Hemisphere:** volume \( \tfrac23\pi r^3 \); curved surface \( 2\pi r^2 \); total (with base) \( 3\pi r^2 \).
- **Pyramid:** volume \( \tfrac13 \times \text{base area} \times \text{height} \).
- **Frustum** (cone with the top cut off): volume = big cone − small cone (similar cones: ratio of heights = ratio of radii).
- **Example:** find the volume of a cone of radius 7 cm and height 12 cm (\( \pi = \tfrac{22}{7} \)).
  - **Formula:** \( V = \tfrac13\pi r^2 h \)
  - **Solution:** \( \tfrac13 \times \tfrac{22}{7} \times 49 \times 12 = 616 \)
  - **Answer:** 616 cm³
- **Composite solids:** add (or subtract) the parts: a cylinder with a hemisphere on top has volume \( \pi r^2 h + \tfrac23\pi r^3 \).
- **Melting and recasting:** the volume stays the same: a sphere of radius 3 cm melted into cubes of side 1 cm gives \( \tfrac43\pi(27) \approx 113 \) cubes.
- **Units:** 1 m³ = 1 000 000 cm³; **1 litre = 1000 cm³**.
- **Similar solids:** length ratio k → surface area ratio \( k^2 \) → volume ratio \( k^3 \).

## The earth as a sphere: latitudes and longitudes
- Take the earth as a sphere of radius **R ≈ 6400 km**.
- **Great circles** have the earth's centre as their centre (radius R): the **equator** and every **meridian (line of longitude)**.
- **Small circles** are circles of **latitude** other than the equator. The radius of the circle of latitude θ is \( r = R\cos\theta \).
- **Latitude** is measured north or south of the equator (0° to 90°); **longitude** east or west of the Greenwich meridian (0° to 180°).
- **Distance along a meridian** (same longitude) between latitudes differing by θ: \( \dfrac{\theta}{360} \times 2\pi R \).
- **Distance along a circle of latitude** θ between longitudes differing by α: \( \dfrac{\alpha}{360} \times 2\pi R\cos\theta \).
- **Difference in latitude or longitude:** **subtract if on the same side** (both N, or both E), **add if on opposite sides** (one N and one S).
- **Example:** P (40°N, 20°E) and Q (40°N, 70°E). Find the distance PQ along the parallel of latitude (R = 6400 km, \( \pi = \tfrac{22}{7} \)).
  - **Given:** α = 70° − 20° = 50°; θ = 40°; cos 40° ≈ 0.766.
  - **Solution:** \( \dfrac{50}{360} \times 2 \times \tfrac{22}{7} \times 6400 \times 0.766 \)
  - **Answer:** ≈ 4 280 km
- **Nautical miles:** 1 nautical mile is the distance along a great circle subtending **1 minute (1/60°)** at the centre; distance along a great circle = **60 × angle in degrees** nautical miles; along latitude θ: \( 60\alpha\cos\theta \) nautical miles.
- **Time and longitude:** the earth turns 360° in 24 hours, so **15° of longitude = 1 hour** (1° = 4 minutes); places **east are ahead** in time.

## Past questions, step by step
- JAMB 2021: A sector of radius 10.5 cm has angle 48°. Find its perimeter. (π = 22/7)
  - **Formula:** arc \( = \dfrac{\theta}{360} \times 2\pi r \); perimeter = arc + 2 radii
  - **Solution:** \( 2\pi r = 2 \times \tfrac{22}{7} \times 10.5 = 66 \); arc \( = \tfrac{48}{360} \times 66 = 8.8 \); perimeter \( = 8.8 + 2 \times 10.5 = 29.8 \)
  - **Answer:** 29.8 cm
  - **Watch out:** 8.8 cm (the arc alone) is one of the options.
- JAMB 2017: A cylindrical tank holds 3080 m³. Its base diameter is 14 m. Find its depth. (π = 22/7)
  - **Formula:** \( V = \pi r^2 h \)
  - **Solution:** r = 7; base area \( = \tfrac{22}{7} \times 49 = 154 \); \( h = 3080 \div 154 = 20 \)
  - **Answer:** 20 m
- JAMB 2021: The lengths of two similar blocks are in the ratio 2 : 3. The larger has volume 351 cm³. Find the smaller volume.
  - **Formula:** volume ratio = (length ratio)³
  - **Solution:** \( 2^3 : 3^3 = 8 : 27 \); \( 351 \times \tfrac{8}{27} = 13 \times 8 = 104 \)
  - **Answer:** 104 cm³
- JAMB 1996: An arc of length 22 cm subtends \( 3x° \) at the centre of a circle of diameter 14 cm. Find x.
  - **Solution:** circumference \( = \tfrac{22}{7} \times 14 = 44 \); \( \tfrac{3x}{360} \times 44 = 22 \); \( 3x = 180 \Rightarrow x = 60 \)
  - **Answer:** 60°

## Common traps
- **Arc and sector use θ/360**; the full circle is 2πr (length) or πr² (area).
- Cone: **curved surface uses the slant height l**, volume uses the vertical height h.
- Hemisphere total surface is \( 3\pi r^2 \) (curved \( 2\pi r^2 \) + base \( \pi r^2 \)).
- Latitude circles have radius \( R\cos\theta \), not R.
- Same side → subtract; opposite sides → add (for latitude or longitude differences).
- Watch units: convert everything to the same unit before calculating; cm³ ↔ litres.

## Quick revision
- Areas of triangle (including ½ab sin C and Hero's), parallelogram, trapezium, rhombus, circle.
- Arc length, sector area, segment area, chord length; cone from a sector.
- Volumes and surface areas of cube, cuboid, prism, cylinder, cone, sphere, hemisphere, pyramid, frustum, composite solids.
- Earth: great and small circles, distances along meridians and latitudes, nautical miles, time.

=== Easy ways to remember ===
## In one minute
- **Fraction of the circle = θ/360.**
- **Cone and pyramid are one-third of their cylinder or prism.**
- **Latitude radius = R cos θ.**

=== Step: Plane shapes and circles ===
## Areas 🧠 "Half base times height, half sum times height"
- Triangle \( \tfrac12 bh = \tfrac12 ab\sin C \); Hero's \( \sqrt{s(s - a)(s - b)(s - c)} \).
- Trapezium \( \tfrac12(a + b)h \); rhombus \( \tfrac12 d_1 d_2 \).
- Circle: \( 2\pi r \) and \( \pi r^2 \).
- Arc \( \dfrac{\theta}{360} \times 2\pi r \); sector \( \dfrac{\theta}{360} \times \pi r^2 \); segment = sector − triangle.
- Sector rolled into a cone: arc → base circumference, radius → slant height.

=== Step: Solids ===
## Volumes 🧠 "Base area × height; pointy shapes take a third"
- Cylinder \( \pi r^2 h \); cone \( \tfrac13\pi r^2 h \); sphere \( \tfrac43\pi r^3 \); hemisphere \( \tfrac23\pi r^3 \).
- Curved surfaces: cylinder \( 2\pi rh \); cone \( \pi rl \); sphere \( 4\pi r^2 \).
- Cone r = 7, h = 12 → 616 cm³.
- Similar solids: lengths k, areas \( k^2 \), volumes \( k^3 \); 1 litre = 1000 cm³.

=== Step: Latitude and longitude ===
## The earth 🧠 "Along the equator or a meridian use R; along a parallel use R cos θ"
- Same longitude: \( \dfrac{\theta}{360} \times 2\pi R \).
- Same latitude θ: \( \dfrac{\alpha}{360} \times 2\pi R\cos\theta \).
- Same side subtract, opposite sides add.
- 15° of longitude = 1 hour; east is ahead. Great-circle distance = 60 × degrees nautical miles.

## Quick summary
- Plane areas, arcs and sectors.
- Volumes and surface areas of solids.
- Distances on the earth.

## Quick revision: memory hooks
- 🧠 **"Sector = slice of the whole":** arc and sector area are the fraction \( \tfrac{\theta}{360} \) of the circumference and the area.
- 🧠 **"Prism = base × height":** cylinder \( \pi r^2 h \), cuboid lwh, triangular prism (½bh) × length.
- 🧠 **"Pointy things take a third":** cone \( \tfrac13\pi r^2 h \), pyramid \( \tfrac13 \) base × height.
- 🧠 **Sphere "four-thirds pi r cubed", surface "four pi r squared".**
- 🧠 **Similar shapes: length k → area k² → volume k³.**
- 🧠 **Curved surface of a cylinder = "open the label": \( 2\pi r h \)**; of a cone \( \pi r l \) (l = slant height).
- 🧠 **Use π = 22/7 when r is a multiple of 7** — the 7s cancel.
"""

N['Loci'] = r"""
## What a locus is
- A **locus** (plural **loci**) is the **set of all points that satisfy a given condition** — the path traced by a point moving according to a rule.
- In two dimensions a locus is usually a **line, a pair of lines, a circle or a curve**.

## The standard loci
- **Points at a fixed distance r from a fixed point O:** a **circle with centre O and radius r**.
- **Points equidistant from two fixed points A and B:** the **perpendicular bisector of AB**.
- **Points at a fixed distance d from a straight line:** **a pair of lines parallel to it**, one on each side, at distance d. (From a line **segment**, the locus is a "running track" shape: two parallel lines joined by semicircles at the ends.)
- **Points equidistant from two intersecting lines:** the **pair of bisectors of the angles** between the lines (two perpendicular lines). Points equidistant from the two **arms of an angle** (inside it) lie on the **angle bisector**.
- **Points equidistant from two parallel lines:** a line **parallel to both, midway** between them.
- **Points P such that angle APB = 90° (A, B fixed):** a **circle with AB as diameter** (angle in a semicircle).
- **Points P such that angle APB is constant:** an **arc of a circle** through A and B (angles in the same segment).
- **A point moving so that its distance from a fixed point is less than r:** the region **inside** the circle (for "at most r", including the circle).

## Loci in coordinates
- **Fixed distance r from the point (a, b):** \( (x - a)^2 + (y - b)^2 = r^2 \).
  - **Example:** the locus of a point 5 units from the origin is \( x^2 + y^2 = 25 \).
- **Equidistant from \( A(x_1, y_1) \) and \( B(x_2, y_2) \):** set \( PA^2 = PB^2 \) and simplify — you get a straight line (the perpendicular bisector).
  - **Example:** equidistant from (1, 2) and (3, 4): \( (x - 1)^2 + (y - 2)^2 = (x - 3)^2 + (y - 4)^2 \Rightarrow -2x + 1 - 4y + 4 = -6x + 9 - 8y + 16 \Rightarrow 4x + 4y = 20 \). **Answer:** \( x + y = 5 \).
- **Fixed distance from the x-axis:** \( y = \pm d \); from the y-axis: \( x = \pm d \).
- **Equidistant from the x- and y-axes:** \( y = x \) and \( y = -x \).

## Intersection of loci
- A point satisfying **two conditions** lies where the two loci **cross**.
- **Example:** find the points equidistant from A and B **and** 3 cm from A: draw the perpendicular bisector of AB and a circle of radius 3 cm about A; the answer is where they meet (0, 1 or 2 points).
- **Example:** a goat tied by a 4 m rope to a post in an open field can graze within a **circle of radius 4 m**; tied to a ring sliding along a straight rail, it grazes within a band either side of the rail.
- **Treasure problems:** "the treasure is equidistant from two trees and 10 m from the well" — intersect the perpendicular bisector with the circle.
- **Construction of loci:** use compasses for circles and perpendicular bisectors and for angle bisectors; leave arcs visible; shade regions when inequalities are involved ("nearer to A than to B" is the side of the perpendicular bisector containing A).

## Past questions, step by step
- JAMB 1996: Find the equation of the locus of P(x, y) such that PV = PW, where V = (1, 1) and W = (3, 5).
  - **Method:** equal distances → equal squared distances (no square roots).
  - **Solution:** \( (x - 1)^2 + (y - 1)^2 = (x - 3)^2 + (y - 5)^2 \); expand and cancel \( x^2 \), \( y^2 \): \( -2x + 1 - 2y + 1 = -6x + 9 - 10y + 25 \); \( 4x + 8y = 32 \); \( x + 2y = 8 \)
  - **Answer:** x + 2y = 8
  - **Check:** the mid-point (2, 3) must lie on it: 2 + 6 = 8 ✓.
- JAMB 1997: P is equidistant from L and M, and LM = 16 cm. Find the distance of P from LM when P is 10 cm from L.
  - **Fact:** P lies on the perpendicular bisector of LM, so it is above the mid-point.
  - **Solution:** half of LM = 8 cm; Pythagoras: \( d = \sqrt{10^2 - 8^2} = \sqrt{36} = 6 \)
  - **Answer:** 6 cm
- JAMB 1986: U and V are fixed; W moves so that angle UWV is a right angle. What is the locus of W?
  - **Fact:** the angle in a semicircle is 90°.
  - **Answer:** a circle with UV as diameter

## Common traps
- **Equidistant from two points → perpendicular bisector**, not the line through them.
- **Equidistant from two lines → angle bisector(s)**, not the perpendicular bisector.
- Fixed distance from a **line** gives **two** parallel lines, not one.
- Angle APB = 90° gives a **circle** on AB as diameter.
- "Less than" a distance is a **region**; "equal to" is a **line or curve**.

## Quick revision
- Circle (fixed distance from a point).
- Perpendicular bisector (equidistant from two points).
- Parallel lines (fixed distance from a line; midway between parallel lines).
- Angle bisectors (equidistant from two lines).
- Circle on a diameter (right angle subtended).
- Coordinate equations of loci; intersecting loci.

=== Easy ways to remember ===
## In one minute
- **Point → circle; two points → perpendicular bisector; line → parallel lines; two lines → angle bisector.**
- **Right angle on AB → circle with AB as diameter.**
- **Two conditions → where the loci cross.**

=== Step: The four basic loci ===
## Basic loci 🧠 "Point–circle, pair of points–bisector, line–parallels, pair of lines–angle bisector"
- Fixed distance from a point: a circle.
- Equidistant from two points: the **perpendicular bisector** of the line joining them.
- Fixed distance from a line: two parallel lines.
- Equidistant from two crossing lines: the bisectors of the angles between them.
- Midway between two parallel lines: a parallel line in the middle.

=== Step: Loci with angles and regions ===
## Angles and regions 🧠 "Ninety degrees draws a circle"
- ∠APB = 90°: P lies on the circle with diameter AB.
- ∠APB constant: P lies on an arc through A and B.
- "Within r of O": inside the circle; "nearer to A than B": A's side of the bisector.
- A goat on a 4 m rope grazes a circle of radius 4 m.

=== Step: Loci with coordinates ===
## Equations of loci 🧠 "Write the distance condition, square, simplify"
- 5 units from the origin: \( x^2 + y^2 = 25 \).
- 5 units from (2, −1): \( (x - 2)^2 + (y + 1)^2 = 25 \).
- Equidistant from (1, 2) and (3, 4): \( x + y = 5 \) (expand \( PA^2 = PB^2 \)).
- Equidistant from both axes: \( y = \pm x \).

## Quick summary
- The standard loci.
- Loci involving angles and regions.
- Loci as equations; intersecting loci.

## Quick revision: memory hooks
- 🧠 **"One point → circle; two points → perpendicular bisector."**
- 🧠 **"One line → two parallel lines; two lines → angle bisector."**
- 🧠 **"Right angle on AB → circle on AB as diameter"** (angle in a semicircle).
- 🧠 **Coordinate loci: "square both distances and cancel x² and y²"** — what remains is a straight line.
- 🧠 **Check any answer with the mid-point:** the perpendicular bisector always passes through it.
"""

N['Coordinate Geometry'] = r"""
## Points, mid-points and distance
- A point is written (x, y): x across, y up. The origin is (0, 0).
- **Mid-point** of \( A(x_1, y_1) \) and \( B(x_2, y_2) \): \( M = \left(\dfrac{x_1 + x_2}{2}, \dfrac{y_1 + y_2}{2}\right) \).
  - **Example:** the mid-point of (2, −3) and (6, 5) is \( \left(\tfrac82, \tfrac22\right) = (4, 1) \).
  - **Reverse:** if M(4, 1) is the mid-point of A(2, −3) and B, then B = (2 × 4 − 2, 2 × 1 + 3) = **(6, 5)**.
- **Distance** between two points: \( AB = \sqrt{(x_2 - x_1)^2 + (y_2 - y_1)^2} \) (Pythagoras).
  - **Example:** distance between (1, 2) and (7, 10): \( \sqrt{36 + 64} = \sqrt{100} = 10 \).
- **Dividing a line in a ratio m : n** (internally): \( \left(\dfrac{nx_1 + mx_2}{m + n}, \dfrac{ny_1 + my_2}{m + n}\right) \).

## Gradient of a line
- **Formula:** \( m = \dfrac{y_2 - y_1}{x_2 - x_1} = \dfrac{\text{rise}}{\text{run}} \) (change in y over change in x).
- **Example:** gradient of the line through (2, 3) and (5, 12): \( \dfrac{12 - 3}{5 - 2} = 3 \).
- Positive gradient: rises to the right; negative: falls to the right; **horizontal line: gradient 0**; **vertical line: gradient undefined**.
- **Gradient = tan θ**, where θ is the angle the line makes with the positive x-axis: a gradient of 1 means 45°; \( \sqrt3 \) means 60°.
- **Collinear points** (on one line) have the **same gradient** between each pair.

## Parallel and perpendicular lines
- **Parallel lines have equal gradients:** \( m_1 = m_2 \).
- **Perpendicular lines:** \( m_1 \times m_2 = -1 \), i.e. \( m_2 = -\dfrac{1}{m_1} \) ("negative reciprocal"). A line perpendicular to one of gradient \( \tfrac23 \) has gradient \( -\tfrac32 \).
- **Example:** find the equation of the line through (1, 4) perpendicular to \( y = 2x - 3 \).
  - **Given:** gradient of the given line = 2, so the new gradient is \( -\tfrac12 \).
  - **Formula:** \( y - y_1 = m(x - x_1) \)
  - **Solution:** \( y - 4 = -\tfrac12(x - 1) \Rightarrow 2y - 8 = -x + 1 \)
  - **Answer:** \( x + 2y = 9 \)
- **Perpendicular bisector of AB:** passes through the mid-point of AB with gradient \( -\dfrac{1}{m_{AB}} \).

## Equations of straight lines
- **Gradient–intercept form:** \( y = mx + c \) — gradient m, cuts the y-axis at (0, c).
- **Point–gradient form:** \( y - y_1 = m(x - x_1) \).
- **Two-point form:** \( \dfrac{y - y_1}{y_2 - y_1} = \dfrac{x - x_1}{x_2 - x_1} \).
- **General form:** \( ax + by + c = 0 \) has gradient \( -\dfrac{a}{b} \) and y-intercept \( -\dfrac{c}{b} \).
- **Intercept form:** \( \dfrac{x}{a} + \dfrac{y}{b} = 1 \) cuts the x-axis at (a, 0) and the y-axis at (0, b).
- **Example:** find the equation of the line through (2, 3) and (4, 7).
  - **Solution:** \( m = \dfrac{7 - 3}{4 - 2} = 2 \); \( y - 3 = 2(x - 2) \)
  - **Answer:** \( y = 2x - 1 \)
- **Example:** find the gradient and intercept of \( 3x - 4y + 8 = 0 \). **Solution:** \( 4y = 3x + 8 \Rightarrow y = \tfrac34 x + 2 \). **Answer:** gradient \( \tfrac34 \), y-intercept 2.
- **Intercepts:** put y = 0 for the x-intercept and x = 0 for the y-intercept.
- **Point of intersection of two lines:** solve their equations simultaneously.
- **Lines parallel to the axes:** \( x = k \) is vertical; \( y = k \) is horizontal.
- **Distance from a point** \( (x_1, y_1) \) to the line \( ax + by + c = 0 \): \( \dfrac{|ax_1 + by_1 + c|}{\sqrt{a^2 + b^2}} \).
- **Angle between two lines:** \( \tan\theta = \left|\dfrac{m_1 - m_2}{1 + m_1 m_2}\right| \).
- **Area of a triangle** with vertices \( (x_1, y_1), (x_2, y_2), (x_3, y_3) \): \( \tfrac12\left|x_1(y_2 - y_3) + x_2(y_3 - y_1) + x_3(y_1 - y_2)\right| \).

## Past questions, step by step
- JAMB 2018: Find the equation of the line through (5, 7) parallel to 7x + 5y = 12.
  - **Fact:** parallel lines keep the same x and y coefficients; only the number changes.
  - **Solution:** the line is \( 7x + 5y = c \); put in (5, 7): \( c = 35 + 35 = 70 \)
  - **Answer:** 7x + 5y = 70
- JAMB 1992: Find the perpendicular distance of (2, 3) from 2x − 4y + 3 = 0.
  - **Formula:** \( d = \dfrac{|ax_1 + by_1 + c|}{\sqrt{a^2 + b^2}} \)
  - **Solution:** top: \( |4 - 12 + 3| = 5 \); bottom: \( \sqrt{4 + 16} = \sqrt{20} = 2\sqrt5 \); \( d = \dfrac{5}{2\sqrt5} = \dfrac{\sqrt5}{2} \)
  - **Answer:** \( \dfrac{\sqrt5}{2} \)
- JAMB 2026: Find the gradient and y-intercept of 2x − 3y = 4.
  - **Method:** make y the subject: y = mx + c.
  - **Solution:** \( -3y = -2x + 4 \); \( y = \tfrac23 x - \tfrac43 \)
  - **Answer:** gradient \( \tfrac23 \), intercept \( -\tfrac43 \)
- JAMB 2021: Find p if the line through (−1, −p) and (−2, 2) is parallel to 2y + 8x − 17 = 0.
  - **Solution:** gradient of the given line: \( y = -4x + \tfrac{17}{2} \), so m = −4; gradient through the points: \( \dfrac{2 - (-p)}{-2 - (-1)} = \dfrac{2 + p}{-1} \); \( \dfrac{2 + p}{-1} = -4 \Rightarrow 2 + p = 4 \Rightarrow p = 2 \)
  - **Answer:** p = 2

## Common traps
- **Perpendicular: negative reciprocal** (flip and change sign); parallel: same gradient.
- In \( m = \dfrac{y_2 - y_1}{x_2 - x_1} \), keep the **same order** top and bottom.
- For \( ax + by + c = 0 \) the gradient is \( -\tfrac ab \), not \( \tfrac ab \).
- Mid-point **adds and halves**; distance **subtracts, squares and roots**.
- A vertical line has no gradient (its equation is x = k).

## Quick revision
- Mid-point and distance formulae; dividing a line in a ratio.
- Gradient from two points; gradient = tan θ; collinearity.
- Parallel: equal gradients; perpendicular: \( m_1 m_2 = -1 \).
- Line equations: y = mx + c, point–gradient, two-point, general and intercept forms.
- Intersection of lines; distance from a point to a line; triangle area.

=== Easy ways to remember ===
## In one minute
- **Mid-point: add and halve. Distance: Pythagoras.**
- **Gradient: rise over run.**
- **Perpendicular gradients multiply to −1.**

=== Step: Mid-point and distance ===
## Two points 🧠 "Average the coordinates; Pythagoras the differences"
- Mid-point of (2, −3) and (6, 5) = (4, 1).
- Missing end: B = 2M − A.
- Distance: \( \sqrt{(x_2 - x_1)^2 + (y_2 - y_1)^2} \): (1, 2) to (7, 10) = 10.
- 3-4-5 and 6-8-10 differences are quick wins.

=== Step: Gradient, parallel and perpendicular ===
## Gradients 🧠 "Parallel are twins, perpendicular flip and switch"
- \( m = \dfrac{y_2 - y_1}{x_2 - x_1} \); horizontal 0, vertical undefined.
- m = tan θ: gradient 1 ↔ 45°.
- Parallel: same m. Perpendicular: \( m_2 = -\tfrac{1}{m_1} \): \( \tfrac23 \to -\tfrac32 \).
- Collinear points: equal gradients.

=== Step: Equations of lines ===
## Line equations 🧠 "y minus y-one equals m times x minus x-one"
- Through (2, 3) and (4, 7): m = 2, \( y = 2x - 1 \).
- \( y = mx + c \): read off m and c; for \( ax + by + c = 0 \), m = \( -\tfrac ab \).
- Through (1, 4) perpendicular to \( y = 2x - 3 \): \( x + 2y = 9 \).
- Intercepts: set the other variable to 0; intersection: solve simultaneously.

## Quick summary
- Mid-point and distance.
- Gradient, parallel and perpendicular lines.
- Equations of straight lines.

## Quick revision: memory hooks
- 🧠 **Gradient "rise over run":** \( m = \dfrac{y_2 - y_1}{x_2 - x_1} \) — keep the **same order** top and bottom.
- 🧠 **"Parallel: same slope; perpendicular: flip and change sign"** (\( m_1 m_2 = -1 \)).
- 🧠 **Mid-point "average the x's, average the y's".** Distance "Pythagoras in disguise": \( \sqrt{(\Delta x)^2 + (\Delta y)^2} \).
- 🧠 **"Make y the subject to read m and c":** y = mx + c.
- 🧠 **Line through a point:** \( y - y_1 = m(x - x_1) \).
- 🧠 **ax + by + c = 0 → gradient \( -\tfrac{a}{b} \)** ("minus x-number over y-number").
"""

N['Trigonometry'] = r"""
## Trigonometric ratios
- In a right-angled triangle, for an angle θ: **opposite** (O) is across from θ, **adjacent** (A) is next to θ, **hypotenuse** (H) is across from the right angle.
- **SOH CAH TOA:** \( \sin\theta = \dfrac{O}{H} \), \( \cos\theta = \dfrac{A}{H} \), \( \tan\theta = \dfrac{O}{A} \).
- **Reciprocal ratios:** \( \csc\theta = \dfrac{1}{\sin\theta} \), \( \sec\theta = \dfrac{1}{\cos\theta} \), \( \cot\theta = \dfrac{1}{\tan\theta} \).
- **Identities:** \( \tan\theta = \dfrac{\sin\theta}{\cos\theta} \); \( \sin^2\theta + \cos^2\theta = 1 \); \( 1 + \tan^2\theta = \sec^2\theta \); \( \sin\theta = \cos(90^\circ - \theta) \).
- **Example:** if \( \sin\theta = \tfrac35 \) and θ is acute, find \( \cos\theta \) and \( \tan\theta \). **Solution:** draw a 3-4-5 triangle: adjacent = 4. **Answer:** \( \cos\theta = \tfrac45 \), \( \tan\theta = \tfrac34 \).
- **Special angles** (learn them — no calculator needed):
  - \( \sin 30^\circ = \tfrac12 \), \( \cos 30^\circ = \tfrac{\sqrt3}{2} \), \( \tan 30^\circ = \tfrac{1}{\sqrt3} \)
  - \( \sin 45^\circ = \cos 45^\circ = \tfrac{\sqrt2}{2} = \tfrac{1}{\sqrt2} \), \( \tan 45^\circ = 1 \)
  - \( \sin 60^\circ = \tfrac{\sqrt3}{2} \), \( \cos 60^\circ = \tfrac12 \), \( \tan 60^\circ = \sqrt3 \)
  - \( \sin 0^\circ = 0 \), \( \cos 0^\circ = 1 \); \( \sin 90^\circ = 1 \), \( \cos 90^\circ = 0 \), tan 90° undefined.

## Angles of any size
- **The four quadrants ("All Students Take Calculus"** — or "ASTC"): in the 1st quadrant (0°–90°) **all** ratios are positive; 2nd (90°–180°) only **sine**; 3rd (180°–270°) only **tangent**; 4th (270°–360°) only **cosine**.
- **Reducing to an acute angle:** \( \sin(180^\circ - \theta) = \sin\theta \); \( \cos(180^\circ - \theta) = -\cos\theta \); \( \tan(180^\circ + \theta) = \tan\theta \); \( \cos(360^\circ - \theta) = \cos\theta \).
  - **Example:** \( \sin 150^\circ = \sin 30^\circ = \tfrac12 \); \( \cos 120^\circ = -\cos 60^\circ = -\tfrac12 \); \( \tan 225^\circ = \tan 45^\circ = 1 \); \( \sin 300^\circ = -\sin 60^\circ = -\tfrac{\sqrt3}{2} \).
- **Solving equations:** \( \sin\theta = \tfrac12 \) for \( 0^\circ \le \theta \le 360^\circ \) gives θ = 30° and 150°. \( \cos\theta = -\tfrac12 \) gives 120° and 240°.

## Angles of elevation and depression
- The **angle of elevation** is measured **upwards** from the horizontal to an object; the **angle of depression** is measured **downwards** from the horizontal.
- **The angle of elevation from A to B equals the angle of depression from B to A** (alternate angles).
- **Example:** from a point 50 m from the foot of a tower, the angle of elevation of the top is 30°. Find the height.
  - **Formula:** \( \tan\theta = \dfrac{\text{opposite}}{\text{adjacent}} \)
  - **Given:** adjacent = 50 m; θ = 30°.
  - **Solution:** \( h = 50\tan 30^\circ = \dfrac{50}{\sqrt3} \approx 28.9 \)
  - **Answer:** about 28.9 m
- **Example:** from the top of a 60 m cliff, the angle of depression of a boat is 45°. The boat is \( \dfrac{60}{\tan 45^\circ} = 60 \) m from the foot of the cliff.

## Bearings
- **Three-figure bearings** are measured **clockwise from north**, always with three digits: east = 090°, south = 180°, west = 270°, north-east = 045°, south-west = 225°.
- **Compass bearings** such as N 40° E (40° east of north = 040°) and S 30° W (30° west of south = 210°).
- **Back bearing:** the bearing of A from B = bearing of B from A **± 180°**. If B is on a bearing of 060° from A, A is on 240° from B.
- **Method:** draw a north line at each point, mark the angles clockwise, then use Pythagoras, SOH CAH TOA, or the sine and cosine rules.
- **Example:** a man walks 8 km north and then 6 km east. Distance from the start = \( \sqrt{64 + 36} = 10 \) km; bearing = \( \tan^{-1}\tfrac68 \approx 036.9^\circ \).

## Solving any triangle: sine and cosine rules
- Label sides a, b, c **opposite** angles A, B, C.
- **Sine rule:** \( \dfrac{a}{\sin A} = \dfrac{b}{\sin B} = \dfrac{c}{\sin C} \) — use when you know **two angles and a side**, or **two sides and an angle opposite one of them**.
- **Cosine rule:** \( a^2 = b^2 + c^2 - 2bc\cos A \), or for an angle \( \cos A = \dfrac{b^2 + c^2 - a^2}{2bc} \) — use with **two sides and the included angle**, or **all three sides**.
- **Example:** in triangle ABC, b = 5 cm, c = 8 cm and A = 60°. Find a.
  - **Formula:** \( a^2 = b^2 + c^2 - 2bc\cos A \)
  - **Solution:** \( a^2 = 25 + 64 - 2(5)(8)(\tfrac12) = 89 - 40 = 49 \)
  - **Answer:** a = 7 cm
- **Example:** in triangle PQR, angle P = 30°, angle Q = 45° and p = 4 cm. Find q. **Solution:** \( \dfrac{q}{\sin 45^\circ} = \dfrac{4}{\sin 30^\circ} \Rightarrow q = 8 \times \tfrac{\sqrt2}{2} \). **Answer:** \( 4\sqrt2 \approx 5.66 \) cm.
- **Area of a triangle:** \( \tfrac12 ab\sin C \). Two sides 6 cm and 10 cm with 30° between: area \( = \tfrac12 \times 6 \times 10 \times \tfrac12 = 15 \) cm².

## Graphs of sine and cosine
- \( y = \sin x \): starts at 0, **maximum 1 at 90°**, 0 at 180°, **minimum −1 at 270°**, 0 at 360°.
- \( y = \cos x \): starts at **1**, 0 at 90°, −1 at 180°, 0 at 270°, 1 at 360°.
- Both have **period 360°** and **amplitude 1** (range −1 to 1). \( y = a\sin bx \) has amplitude |a| and period \( \dfrac{360^\circ}{b} \): \( y = 3\sin 2x \) has amplitude 3 and period 180°.
- **Using the graphs:** read the angles where the curve meets a horizontal line \( y = k \) to solve \( \sin x = k \); the curves of sin x and cos x cross at 45° and 225°.
- **Tan graph:** period 180°, undefined (asymptotes) at 90° and 270°.

## Past questions, step by step
- JAMB 1985: In triangle XYZ, XY = 13 cm, YZ = 9 cm, XZ = 11 cm and angle XYZ = θ. Find cos θ.
  - **Formula (cosine rule):** \( \cos Y = \dfrac{x^2 + z^2 - y^2}{2xz} \) — the side **opposite** the angle is subtracted.
  - **Given:** the sides next to Y are 13 and 9; the side opposite Y is XZ = 11
  - **Solution:** \( \cos\theta = \dfrac{13^2 + 9^2 - 11^2}{2 \times 13 \times 9} \); \( = \dfrac{169 + 81 - 121}{234} \); \( = \dfrac{129}{234} = \dfrac{43}{78} \)
  - **Answer:** \( \dfrac{43}{78} \)
- JAMB 2026: A triangle has sides 13 cm, 14 cm and 15 cm. Find its area and the height onto the 14 cm side.
  - **Formula (Heron):** \( s = \tfrac{a + b + c}{2} \), area \( = \sqrt{s(s - a)(s - b)(s - c)} \)
  - **Solution:** \( s = 21 \); area \( = \sqrt{21 \times 8 \times 7 \times 6} = \sqrt{7056} = 84 \); height \( = \dfrac{2 \times 84}{14} = 12 \)
  - **Answer:** 84 cm² and 12 cm
- JAMB 2020: A surveyor walks 500 m up a hill sloping at 30°. Find the height he rises.
  - **Solution:** the slope is the hypotenuse; height is opposite 30°; \( h = 500 \sin 30° = 500 \times \tfrac12 = 250 \)
  - **Answer:** 250 m
- JAMB 1992: X is due east of Y; Z is \( 6\sqrt3 \) km due south of Y, and XZ = 12 km. Find the bearing of Z from X.
  - **Solution:** right angle at Y; \( \sin \angle YXZ = \dfrac{6\sqrt3}{12} = \dfrac{\sqrt3}{2} \Rightarrow \angle YXZ = 60° \); from X, west is 270°, and Z is 60° south of west; bearing \( = 270° - 60° = 210° \)
  - **Answer:** 210°

## Common traps
- **Label the sides from the angle you are using.**
- ASTC: sine is positive in the 2nd quadrant, so \( \sin 150^\circ \) is positive, but \( \cos 150^\circ \) is negative.
- Bearings are **clockwise from north** and need **three figures** (045°, not 45°).
- **Elevation from below = depression from above.**
- Cosine rule has **minus 2bc cos A**; with an obtuse A, cos A is negative so the term becomes plus.
- Sine rule with a side and an angle opposite: there may be **two** possible angles (θ and 180° − θ).

## Quick revision
- SOH CAH TOA; reciprocal ratios; identities; special angles.
- Quadrants (ASTC) and related acute angles.
- Elevation and depression; bearings and back bearings.
- Sine rule, cosine rule, area ½ab sin C.
- Graphs of sin and cos: period, amplitude, reading solutions.

=== Easy ways to remember ===
## In one minute
- **SOH CAH TOA.**
- **All Students Take Calculus** for the signs.
- **Bearings: from north, clockwise, three figures.**

=== Step: Ratios and special angles ===
## Ratios 🧠 "Some Old Horses Can Always Hear Their Owners Approach"
- \( \sin = \tfrac OH \), \( \cos = \tfrac AH \), \( \tan = \tfrac OA \).
- \( \sin\theta = \tfrac35 \to \cos\theta = \tfrac45, \tan\theta = \tfrac34 \) (3-4-5 triangle).
- sin 30 = ½, cos 60 = ½, tan 45 = 1, sin 60 = \( \tfrac{\sqrt3}{2} \), tan 60 = √3.
- \( \sin^2\theta + \cos^2\theta = 1 \); \( \tan\theta = \tfrac{\sin\theta}{\cos\theta} \).
- Quadrants: All, Sin, Tan, Cos positive; sin 150° = ½, cos 120° = −½.

=== Step: Elevation, depression and bearings ===
## Heights and directions 🧠 "Look up — elevation; look down — depression; north then clockwise"
- Tower 50 m away at 30° elevation: \( h = 50\tan 30^\circ \approx 28.9 \) m.
- Elevation from A = depression from B.
- Three-figure bearings: east 090°, south 180°, west 270°.
- Back bearing = bearing ± 180°.
- 8 km north then 6 km east → 10 km away.

=== Step: Sine rule, cosine rule and graphs ===
## Any triangle 🧠 "Pairs → sine rule; sandwich or three sides → cosine rule"
- \( \dfrac{a}{\sin A} = \dfrac{b}{\sin B} \): two angles and a side.
- \( a^2 = b^2 + c^2 - 2bc\cos A \): b = 5, c = 8, A = 60° → a = 7.
- Area \( \tfrac12 ab\sin C \).
- sin and cos: period 360°, amplitude 1; \( y = 3\sin 2x \): amplitude 3, period 180°.

## Quick summary
- Trigonometric ratios, identities and special angles.
- Angles of any size.
- Elevation, depression and bearings.
- Sine and cosine rules; graphs.

## Quick revision: memory hooks
- 🧠 **SOH CAH TOA:** Sine = Opposite/Hypotenuse, Cosine = Adjacent/Hypotenuse, Tangent = Opposite/Adjacent.
- 🧠 **"All Students Take Chemistry"** (ASTC) for the quadrants from 0° anticlockwise: **A**ll positive, then **S**ine, then **T**an, then **C**os.
- 🧠 **Triples to know:** 3-4-5, 5-12-13, 8-15-17, 7-24-25. ⚡ sin θ = 3/5 → tan θ = 3/4 at once.
- 🧠 **Special angles:** sin 30° = ½, sin 60° = \( \tfrac{\sqrt3}{2} \), sin 45° = \( \tfrac{1}{\sqrt2} \); cos is the same list **backwards**.
- 🧠 **Sine rule for "pairs", cosine rule for "three sides or two sides and the angle between".**
- 🧠 **Bearings: "North, clockwise, three figures"** (045°, not 45°).
- 🧠 **Elevation looks up, depression looks down, and they are equal** (alternate angles).
"""
