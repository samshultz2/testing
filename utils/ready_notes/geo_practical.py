"""Geography notes, part 1: practical geography (maps, scale and measurement,
map reading, statistical data, elementary surveying, GIS). N = {topic: body}."""

N = {}

N['Maps'] = r"""
## What a map is
- A **map** is a **representation of the whole or part of the earth's surface on a flat surface, drawn to scale**. A **plan** is a large-scale drawing of a small area (a school compound, a house). A **globe** is a model of the earth.
- Every good map has: a **title**, a **scale**, a **key (legend)** explaining the symbols, a **north direction (north arrow)**, a **frame/border** and, on topographical maps, a **grid** (eastings and northings).

## Types of maps
- **Topographical maps** show **both natural and man-made features** of a small area in detail: relief (contours, spot heights, trigonometrical stations), drainage (rivers, swamps, lakes), vegetation, settlements, roads, railways, footpaths, boundaries.
- **Atlas maps (small-scale)** show large areas — continents, countries — with less detail.
- **Thematic (special-purpose) maps** show one theme: population, rainfall, vegetation, geology, political divisions, land use, minerals.
- **Cadastral maps** show property boundaries; **sketch maps** are rough maps drawn without exact measurement.

## Scale on maps
- A **large-scale map** (e.g. 1:2,500, 1:25,000, 1:50,000) shows a **small area in great detail**. A **small-scale map** (e.g. 1:1,000,000 and smaller) shows a **large area with little detail**. The **bigger the number after "1:"**, the **smaller the scale**.

## Ways relief is shown on maps
- **Contours**: lines joining places of **equal height above sea level**; the difference in height between two neighbouring contours is the **vertical interval (VI)**.
- **Spot heights**: dots with the height written beside them. **Trigonometrical stations**: triangles with a height (e.g. "▲950"), points fixed by survey, usually on hilltops.
- **Layer tinting (colour)**, **hachures** (short lines in the direction of slope), **hill shading**, **form lines** (broken contours) and **bench marks** are other methods.

## Conventional signs
- Maps use agreed symbols: blue for water (rivers, lakes, swamps), green for vegetation, brown for contours, black or red for roads, a line with cross-bars for railways, dots or blocks for settlements, crosses for churches, crescents or small domes for mosques.

## Grid references
- A **grid** is made of **eastings** (vertical lines, numbered from west to east) and **northings** (horizontal lines, numbered from south to north).
- To give a **six-figure grid reference**, read the **eastings first, then the northings** ("along the corridor, then up the stairs"): e.g. **098172** = easting 09.8, northing 17.2.

## Uses of maps
- Maps are used for **locating places**, **planning** (towns, roads, farms), **navigation** (pilots, sailors, drivers), **military operations**, **teaching**, **tourism**, showing the **distribution** of resources and population, **administration** (boundaries) and **weather forecasting**.

## Enlarging and reducing maps
- A map can be **enlarged** or **reduced** using the **square (grid) method**: draw a grid over the original and a larger or smaller grid on new paper, then copy the details square by square. **Doubling the linear scale makes the area four times as large.**
- Other methods: the **pantograph**, photocopying and computers.

## Latitude and longitude on maps
- Atlas maps use **lines of latitude (parallels)** running east–west and **lines of longitude (meridians)** running north–south to locate places, e.g. **Lagos is about 6°N, 3°E**. Topographical maps use the **grid**.

## Features commonly identified on topographical maps
- **Physical**: hills, ridges, spurs, valleys, rivers, swamps, lakes, coastlines, vegetation (forest, grassland).
- **Cultural (man-made)**: settlements, roads (major, minor, footpaths), railways, bridges, schools, churches, mosques, markets, post offices, rest houses, quarries, plantations, boundaries, dams and reservoirs.

## Common traps
- **Large scale = small area, more detail** (1:25,000 is larger than 1:250,000).
- Contours join places of **equal height**; isobars, isohyets and isotherms are weather maps, not relief.
- Grid references: **eastings first**.
- A trigonometrical station is a surveyed height point, often shown as a triangle on a hilltop.

## Quick revision
- Meaning and essentials of a map.
- Types: topographical, atlas, thematic, cadastral, sketch.
- Large versus small scale.
- Methods of showing relief.
- Conventional signs and grid references.

=== Easy ways to remember ===
## In one minute
- **Map essentials: Title, Scale, Key, North, Frame (TSKNF).**
- **Big number after 1: = small scale.**
- **Eastings first, then northings.**

=== Step: What a map must have ===
## The parts of a map 🧠 "TSKNF"
- A map shows part of the earth on a flat surface, drawn to scale.
- It needs a title, scale, key, north arrow and frame; topographical maps add a grid.
- Topographical maps show natural and man-made features of a small area; atlas maps show large areas with little detail.
- Thematic maps show one theme such as rainfall or population.

=== Step: Showing relief ===
## Heights on maps 🧠 "Contour, Spot, Trig, Tint"
- Contours join places of equal height; the gap between two contours is the vertical interval.
- Spot heights are dots with heights; trigonometrical stations are surveyed points shown with a triangle.
- Layer tints, hachures and hill shading are other ways to show relief.
- Close contours mean a steep slope; widely spaced contours mean a gentle slope.

=== Step: Scale and grid ===
## Reading a grid 🧠 "Along the corridor, up the stairs"
- Large-scale maps such as 1:25,000 show small areas in detail; small-scale maps show big areas.
- The bigger the number after 1:, the smaller the scale.
- Six-figure grid reference: three figures of easting first, then three of northing.
- Example: 098172 means easting 09.8 and northing 17.2.

## Quick summary
- Map essentials and types.
- Large and small scale.
- Relief methods and grid references.
"""

N['Scale and Measurement'] = r"""
## Kinds of scale
- **Scale** is the **ratio of distance on the map to the actual distance on the ground**.
- **Representative fraction (RF) or ratio**: e.g. **1:50,000** means 1 unit on the map = 50,000 of the same units on the ground (1 cm = 50,000 cm = 0.5 km).
- **Statement scale**: in words, e.g. "1 cm represents 0.5 km". **Linear (graphic) scale**: a line divided into units of ground distance.
- **Converting**: to change RF to a statement scale in km, divide the denominator by **100,000** (cm in 1 km). **1:12,500 → 1 cm represents 0.125 km**; 1:50,000 → 1 cm = 0.5 km; 1:100,000 → 1 cm = 1 km.
- **Arranging scales**: the **larger the denominator, the smaller the scale**. In **ascending order of size of scale**: 1:300,000, 1:200,000, 1:50,000, 1:200.

## Measuring distance
- **Straight-line distance ("as the crow flies")**: measure the straight line between two points with a ruler and convert with the scale. E.g. on a 1:50,000 map, 13 cm = 13 × 0.5 = **6.5 km**.
- **Curved distance (along a road, river or railway)**: use a **piece of thread or string**, the **edge of a paper** (marking off straight sections), or a **map measurer (opisometer)**, then convert.

## Measuring area
- **Square method**: count whole grid squares and half (or more than half) squares, then multiply by the area of one square. On a 1:50,000 map one grid square of 2 cm × 2 cm = **1 km²**.
- **Strip method** and **geometric figures** (rectangles, triangles) are also used.

## Direction and bearing
- **Direction** uses the **cardinal points** (N, E, S, W) and intermediate points (NE, SE, SW, NW and the 16-point compass: NNE, ENE…). Direction is stated **"from" a place**: "the direction of B from A" means stand at A and look at B.
- A **bearing** is the **angle measured clockwise from north** (0°–360°). **East = 090°, South = 180°, West = 270°, North = 360° (000°)**. NE = 045°, SE = 135°, SW = 225°, NW = 315°, **NNW = 337.5°**.
- **True north** points to the North Pole; **magnetic north** is where the compass needle points. The angle between them is the **magnetic declination (magnetic variation)**. A bearing taken from true north is a **true bearing**; from magnetic north a **magnetic bearing**.
- **Back bearing**: add **180°** if the bearing is less than 180°; subtract 180° if it is more. If the bearing of J from K is **228°**, the bearing of K from J is **228 − 180 = 48°**. If M is due west of N, the bearing of M from N is **270°**.

## Gradient
- **Gradient = vertical interval (difference in height) ÷ horizontal equivalent (ground distance)**, both in the **same units**, expressed as **1 in n** or **1:n**.
- Example: a rise of 100 m over 2.8 km (2,800 m) → 100/2,800 = **1 in 28**.
- **The smaller the n, the steeper the slope**: 1 in 134 is steeper than 1 in 153, 1 in 315, 1 in 351 or 1 in 531.
- Slopes on maps: **even (uniform)** — contours **equally spaced**; **concave** — contours close at the top, wide at the bottom; **convex** — wide at the top, close at the bottom; **steep** — contours close together; **gentle** — far apart.

## Distance on the globe
- **One degree of latitude ≈ 111 km** (69 miles). Distance between two places on the same meridian = **difference in latitude × 111 km** (add the latitudes if they are on opposite sides of the equator).
- Example: 6°N and 12°N → 6 × 111 = **666 km**; 5°30'N to 51°30'N → 46 × 111 = **5,106 km**; 27°S and 23.5°N → 50.5 × 111 ≈ 5,606 km.

## Common traps
- **Bearing is measured clockwise from north**; west is 270°, not 90°.
- Back bearing: ±180°.
- **Gradient 1 in a smaller number is steeper.**
- 1:12,500 means 1 cm = 0.125 km (divide by 100,000).
- "Ascending order" of scales runs from the **largest denominator** (smallest scale) to the smallest denominator.
- Even slope = **equally spaced** contours.

## Quick revision
- Types of scale and conversions.
- Measuring straight and curved distances; area by squares.
- Direction, bearing, back bearing, magnetic declination.
- Gradient = VI ÷ HE; slope types.
- 1° of latitude = 111 km.

=== Easy ways to remember ===
## In one minute
- **Bearing: clockwise from North; E 90, S 180, W 270.**
- **Back bearing ± 180.**
- **Gradient = height ÷ distance; smaller n = steeper.**
- **1° latitude = 111 km.**

=== Step: Scale and distance ===
## Converting scales 🧠 "Divide by 100,000 for km"
- RF 1:50,000 means 1 cm on the map is 50,000 cm (0.5 km) on the ground.
- Straight distance: ruler, then multiply by the scale; curved distance: thread, paper edge or opisometer.
- Area: count grid squares; a 2 cm square on 1:50,000 is 1 km².
- Bigger denominator, smaller scale.

=== Step: Direction and bearing ===
## Bearings 🧠 "Never Eat Soggy Weetabix, clockwise"
- Bearing is the angle clockwise from north: N 000/360, E 090, S 180, W 270.
- NE 045, SE 135, SW 225, NW 315, NNW 337.5.
- Back bearing: add or subtract 180; 228 becomes 48.
- Magnetic declination is the angle between true north and magnetic north.

=== Step: Gradient and slopes ===
## How steep 🧠 "Rise over run"
- Gradient = vertical interval divided by horizontal distance in the same units.
- 100 m rise over 2,800 m gives 1 in 28.
- Smaller second number means steeper: 1 in 134 is steeper than 1 in 531.
- Even slope: equal contour spacing; concave: close at top; convex: close at bottom.

## Quick summary
- Scale types and conversion.
- Distance, area, bearing and gradient methods.
- Latitude distance: 111 km per degree.
"""

N['Map Reading and Interpretation'] = r"""
## What map reading involves
- **Map reading** is **identifying and describing the features shown on a map** using the key. **Map interpretation** is **explaining the relationships** between them — why settlements, roads and activities are where they are.
- Questions usually ask about **relief, drainage, vegetation, settlement, communication (transport), and human activities (occupations)**, plus measurements (distance, bearing, gradient, height).

## Relief features from contours
- **Hill**: closed contours with height increasing inwards. **Ridge**: a long, narrow highland. **Spur**: a tongue of highland projecting into lowland — the **V of the contours points to lower ground**. **Valley**: V of the contours points **to higher ground** (upstream).
- **Col (saddle)**: a low point between two hills. **Gap / pass**: a deep col or a way through a ridge (often used by roads). **Plateau**: high, flat-topped land with steep edges. **Escarpment (scarp)**: a steep slope on one side and a gentle slope (dip slope) on the other. **Conical hill**, **knoll** (small hill), **cliff** (contours meeting), **gorge** (steep, narrow valley).
- **Watershed (water parting)**: a **highland area that separates the headstreams of rivers flowing in different directions**. Roads often run **along watersheds** to avoid river crossings.
- **Relative relief**: the **difference in elevation between the highest and the lowest points in an area**. The **vertical interval** is the height difference between two successive contours.
- **Inter-visibility**: two points can see each other if **no higher ground (hill, ridge or convex slope)** lies between them. Draw a section between them to check.

## Drainage
- Rivers are drawn in blue; **direction of flow**: from high to low ground — check contours and spot heights and the way tributaries join. **Confluence**: where two rivers meet.
- **Drainage patterns**: **dendritic** (tree-like; uniform rock), **trellis** (rectangular; alternate hard and soft rocks), **radial** (from a central dome or volcano), **centripetal** (into a basin), **parallel**, **rectangular**.
- **Floodplains** and **swamps** lie on low, flat land; settlements avoid them. A road crossing a floodplain uses an **embankment**; rivers are crossed by **bridges**, **fords** and ferries. Streams that disappear may sink into **permeable rock** or end in swamps or inland drainage.
- **River stages** from the map: **youthful** — narrow V-valley, waterfalls, rapids, steep gradient; **mature** — wider valley, meanders; **old** — wide floodplain, large meanders, ox-bow lakes, swamps, braiding.

## Settlement and communication
- **Settlement patterns**: **nucleated** (compact, clustered), **dispersed (scattered)**, **linear** (along a road, river or ridge), **nodal** (where routes meet). **Wet-point** settlements are near water; **dry-point** settlements are on raised sites in marshy areas.
- **Functions of a town** from its map features: **administrative** (offices, rest house, police), **educational** (schools), **religious** (church, mosque), **commercial** (market), **transport** (junctions, station), **mining** (quarries, mine symbols), **fishing** (coastal or riverine villages).
- **Roads and railways** follow **valleys, gentle slopes, ridges and gaps**, and avoid steep slopes, swamps and floodplains. Steep slopes and swamps explain **few roads or settlements**.

## Human activities (occupations)
- **Farming** where land is gentle and fertile, with plantations or farm symbols; **fishing** near rivers, lakes and coasts; **lumbering** in forest reserves; **mining / quarrying** where quarries and mines are shown; **trading / commerce** in nodal towns with markets.

## Drawing cross-sections
- Lay a paper along the line, mark where each contour crosses with its height, transfer to a graph with a **suitable vertical scale**, then join the points smoothly. The **vertical exaggeration = horizontal scale ÷ vertical scale**.

## Common traps
- **Spur: V points downhill; valley: V points uphill** (to the river's source).
- Watershed = highland separating river headstreams.
- Relative relief = highest minus lowest point.
- A **road over a floodplain uses an embankment**.
- Inter-visibility is blocked by a **higher ridge or convex slope** between the points.

## Quick revision
- Map reading versus interpretation.
- Contour features: hill, ridge, spur, valley, col, gap, plateau, escarpment.
- Drainage direction, patterns and river stages.
- Settlement patterns and functions.
- Routes, occupations and cross-sections.

=== Easy ways to remember ===
## In one minute
- **Spur V → lowland; valley V → highland.**
- **Trellis = hard and soft rock; dendritic = uniform rock; radial = dome.**
- **Roads use valleys, gaps and ridges; avoid swamps and steep slopes.**

=== Step: Landforms from contours ===
## Reading contours 🧠 "V points where water comes from"
- Closed rising contours: a hill; long highland: a ridge.
- Spur: contours bend with the V towards low ground; valley: V towards high ground.
- Col is a low point between hills; a gap is a passage through a ridge used by roads.
- Watershed separates river headstreams; relative relief is highest minus lowest point.

=== Step: Drainage and rivers ===
## Rivers on a map 🧠 "Dendritic tree, Trellis grid, Radial wheel"
- Rivers flow from high to low ground; a confluence is where two rivers meet.
- Dendritic forms on uniform rock; trellis on alternate hard and soft rock; radial from a dome.
- Youthful river: V-valley and waterfalls; old river: floodplain, meanders, ox-bow lakes.
- Roads cross floodplains on embankments and rivers on bridges.

=== Step: People on the map ===
## Settlements and activities 🧠 "Where is the land kind?"
- Patterns: nucleated, dispersed, linear along routes, nodal at junctions.
- Functions from symbols: market (commerce), quarry (mining), school (education), offices (administration).
- Few settlements on steep slopes and swamps; many on gentle, well-drained land near water.
- Cross-section: mark contour heights along a line, plot and join smoothly.

## Quick summary
- Contour landforms and inter-visibility.
- Drainage patterns and river stages.
- Settlement, routes, occupations and cross-sections.
"""

N['Interpretation of Statistical Data'] = r"""
## Why statistics are presented in diagrams
- Data on population, production, rainfall, temperature, trade and so on are shown in **graphs, charts and maps** so that **comparisons and trends can be seen quickly**.

## Graphs
- **Line graph**: shows **change over time** (temperature, population growth, production over years). **Climate graphs** combine a **line for temperature** and **bars for rainfall**.
- **Bar graph (histogram style)**: separate bars for each item; **compound (divided) bars** show parts of a total; **multiple bars** compare items side by side.

## Pie chart (divided circle)
- A circle divided into sectors in proportion to each item's share; information is shown in **degrees** (360° for the whole).
- **Angle of a sector = (value ÷ total) × 360°**. **Value from an angle = (angle ÷ 360) × total**. **Percentage = (angle ÷ 360) × 100**.
- Examples: an item of 108° = 108/360 × 100 = **30%**; if a city has 500,000 people and ward 4 is 54°, ward 4 = 54/360 × 500,000 = **75,000**.
- **Advantage**: shows proportions at a glance. **Disadvantage**: **it is difficult to compare the component parts** when there are many small sectors, and exact values are hard to read.

## Other methods
- **Proportional circles / squares / spheres**: the **area** of the symbol is proportional to the value; they are commonly used to show **population distribution** (city sizes) or production at places.
- **Dot maps**: each dot represents a fixed number (population, livestock). **Choropleth maps**: areas shaded according to density (e.g. population density). **Isopleth maps**: lines of equal value — **isohyets (rainfall), isotherms (temperature), isobars (pressure)**. **Flow-line maps**: width of line shows volume of traffic or trade.
- **Pictograms**: pictures represent quantities.

## Simple statistics
- **Mean (average)** = total ÷ number of items: **mean monthly temperature**, **mean annual rainfall** (add all the years' totals and divide by the number of years).
- **Mode**: the most frequent value (the **modal temperature** is the one that occurs most often). **Median**: the middle value when arranged in order.
- **Range** = highest − lowest: **annual range of temperature** = hottest month − coldest month.
- **Percentage share** = (part ÷ total) × 100. **Growth rate** = (increase ÷ original) × 100 (divide by the number of years for an annual rate): a town growing from 210,000 to 280,000 in 5 years grew by 70,000/210,000 = 33.3%, i.e. about **6.7% a year**.
- **Population density** = population ÷ area.

## Reading and interpreting
- Always check the **title, units, scale and key**; read the highest and lowest values, totals and trends; then explain them geographically.

## Choosing a method and its merits
- **Line graphs** are best for **continuous data over time**; they are easy to draw but can mislead if the vertical scale is badly chosen.
- **Bar graphs** are simple and easy to compare; **compound bars** show both the total and its parts but are hard to read when parts are many.
- **Dot maps** show **distribution** clearly but counting dots is slow; **choropleth maps** show **density** by shading but suggest sudden changes at boundaries; **isopleths** suit **continuous** values such as rainfall and temperature.
- **Proportional circles** save space and show large differences, but exact values are hard to read; **flow maps** show the direction and volume of movement (traffic, trade, migration).
- **Tables** give exact figures but trends are hard to see at a glance.

## Worked examples
- Livestock: if the total is 6 million and cattle are 40%, cattle = 0.4 × 6,000,000 = **2,400,000**.
- Population density: 140,000,000 people on 500,000 km² = **280 persons per km²**; 75,000,000 on 250,000 km² = **300 per km²**.
- Birth rate: 3,000,000 births in a population of 150,000,000 = 3,000,000/150,000,000 × 1,000 = **20 per 1,000**.

## Common traps
- Pie chart angles add to **360°**; value = angle/360 × total.
- **Proportional circles** usually show **population distribution**.
- Mean annual rainfall over 35 years: **sum of the annual totals ÷ 35**.
- Range = maximum − minimum; mode = most frequent value.

## Quick revision
- Line, bar, compound bar and climate graphs.
- Pie chart formulas and drawbacks.
- Proportional circles, dot, choropleth, isopleth, flow maps.
- Mean, mode, median, range, percentage, growth rate.

=== Easy ways to remember ===
## In one minute
- **Pie: value/total × 360; angle/360 × total.**
- **Range = top − bottom; Mode = most common; Mean = total ÷ count.**
- **Isohyet rain, Isotherm heat, Isobar pressure.**

=== Step: Charts and graphs ===
## Picking the diagram 🧠 "Line for time, Pie for parts"
- Line graphs show change over time; climate graphs use a line for temperature and bars for rainfall.
- Bar graphs compare items; compound bars show parts of a whole.
- Pie charts show shares in degrees of 360.
- Proportional circles show city sizes or population distribution.

=== Step: Pie chart sums ===
## Working with degrees 🧠 "Out of 360"
- Angle = value divided by total, times 360.
- Value = angle divided by 360, times the total; 54 degrees of 500,000 is 75,000.
- Percentage = angle divided by 360, times 100; 108 degrees is 30 percent.
- Drawback: hard to compare many small parts exactly.

=== Step: Averages and ranges ===
## Simple statistics 🧠 "Mean, Mode, Median, Range"
- Mean = total divided by the number of items, e.g. mean annual rainfall over 35 years.
- Mode is the most frequent value; median is the middle value.
- Annual range of temperature = hottest month minus coldest month.
- Growth rate = increase divided by original, times 100, shared over the years.

## Quick summary
- Graph and map types for data.
- Pie chart calculations.
- Mean, mode, median, range and growth rates.
"""

N['Elementary Surveying'] = r"""
## What surveying is
- **Surveying** is the **measurement of the relative positions of points on the earth's surface** so that a map or plan can be drawn. **Reconnaissance** — **walking round the area to study it and make notes and a rough sketch** — is the **first stage and is common to all survey methods**.

## Chain survey
- The **basic principle is to measure distances** (no angles): the area is divided into **triangles** (the triangle is the only figure fixed by its three sides).
- **Equipment**: **chain or measuring tape**, **ranging poles** (to **mark straight lines** — to line up **three or more points along a straight line**), **arrows / pegs** (to mark chain lengths and stations), **offset rod**, **optical square or cross staff** (to **set out lines at right angles to the chain line**), field book. A **prismatic compass is not needed** for a chain survey.
- **Offsets** are short perpendicular measurements from the chain line to features (trees, buildings, river banks). **Offset measurement is common to both chain and prismatic compass surveys.**
- **Obstacles** on the survey line (ponds, buildings) are overcome by **laying offsets** or by using **similar triangles**.
- **Advantages**: **simple, cheap equipment, relatively more accurate results** than a compass survey; best for **small, fairly open and level areas (plains)**. **Disadvantages**: slow, unsuitable for **large, rugged, built-up or thickly vegetated areas**.

## Prismatic compass survey (compass traverse)
- The **prismatic compass** is used to **obtain the bearings of features** (angles from **magnetic north**); distances are measured with a chain or tape.
- **Open traverse**: starts and ends at different points — suitable for **long narrow features such as roads, rivers, railways and marshy areas** (where you cannot return).
- **Closed traverse**: returns to the starting point (or connects two stations whose positions are known); the **compass is read at each point and plotted as a check**. If the last point fails to meet the first, the gap is the **error (closing error) of closure**, distributed by the **Bowditch method**.
- **Precautions**: keep the compass **horizontal (level)**, away from **iron objects** (metal, cars, power lines), read the bearing carefully, take **forward and back bearings** (they differ by 180°).
- **Advantages**: quick, good for **large areas**; **disadvantage**: **less accurate**, affected by local magnetic attraction; it **cannot be used to survey a large area very accurately**.

## Plane table survey
- A **drawing board on a tripod** with an **alidade** (sighting rule) — the map is **drawn in the field** as observations are made. **Methods**: radiation, intersection, traversing, resection.
- **Advantages**: **fast**, no field book needed, mistakes seen at once. **Disadvantages**: **not an all-weather method** (rain spoils the paper), equipment is bulky.

## Levelling and slope instruments
- **Abney level**: measures the **angle of inclination (slope)** and heights. **Clinometer (Watkin's clinometer)**: measures **angles of ground slopes**. **Dumpy level and staff**: levelling (heights). **Theodolite**: measures horizontal and vertical angles accurately.

## Simple distance measurement
- **Pacing** is the **simplest method of rapid distance measurement**; others are **tape measurement and chaining**.

## The field book
- Measurements are recorded in a **field book**: the **chain line is drawn up the middle of the page**, chainages written in it, and **offsets** written to the left or right with sketches of the features. A clear field book lets the plan be drawn accurately later.

## Common traps
- Chain survey measures **distances only**; compass survey measures **bearings**.
- **Ranging poles mark straight lines**; the **optical square sets right angles**.
- **First stage of any survey: reconnaissance.**
- **Open traverse** suits **roads, rivers and marshes**; closed traverse gives an **error of closure**.
- Abney level and clinometer measure **slope angles**.
- **Pacing** is the simplest rapid method.

## Quick revision
- Meaning of surveying and reconnaissance.
- Chain survey: principle, equipment, offsets, obstacles.
- Compass traverse: open, closed, error of closure, precautions.
- Plane table; Abney level, clinometer, theodolite.

=== Easy ways to remember ===
## In one minute
- **Recce first.**
- **Chain = distances in triangles; Compass = bearings.**
- **Poles = straight lines; Optical square = right angles.**

=== Step: Chain survey ===
## Measuring with a chain 🧠 "Triangles and offsets"
- Principle: measure distances only and divide the area into triangles.
- Ranging poles line up points in a straight line; arrows and pegs mark stations.
- Optical square sets out right angles; offsets fix features from the chain line.
- Best on small, level, open plains; more accurate than compass survey.

=== Step: Compass traverse ===
## Bearings in the field 🧠 "Open for rivers, Closed to check"
- The prismatic compass gives bearings of features from magnetic north.
- Open traverse for roads, rivers and marshy areas; closed traverse returns to the start.
- The gap at the end of a closed traverse is the error of closure.
- Keep the compass level and away from iron objects.

=== Step: Other tools ===
## Plane table and slopes 🧠 "Draw as you go"
- The plane table draws the map in the field; it is fast but not an all-weather method.
- Abney level and clinometer measure angles of slope.
- Theodolite measures angles precisely; dumpy level measures heights.
- Pacing is the simplest way to measure distance quickly.

## Quick summary
- Reconnaissance and chain survey.
- Compass traverse and error of closure.
- Plane table and slope instruments.
"""

N['Geographic Information System (GIS)'] = r"""
## Meaning of GIS
- A **Geographic Information System (GIS)** is a **computer-based system for capturing, storing, checking, analysing, managing and displaying data that are linked to locations on the earth's surface** (spatial or geographic data).
- It joins **maps** (where things are) with **attribute data** (what they are: population, soil type, rainfall).

## Components of GIS
- **Hardware** (computers, scanners, GPS receivers, printers, plotters), **software** (programs such as ArcGIS, QGIS), **data**, **people (users)** and **methods (procedures)**.

## Sources of GIS data
- **Remote sensing**: collecting information about the earth **from a distance** — **satellite images** and **aerial photographs** taken from aircraft or drones.
- **GPS (Global Positioning System)**: satellites that give the **exact position (latitude, longitude and height)** of a place.
- **Field surveys**, **existing maps** (digitised), **census and statistical records**.

## Types of data
- **Spatial data**: **vector** data (points, lines, polygons — wells, roads, farm boundaries) and **raster** data (grid cells/pixels — satellite images).
- **Attribute (non-spatial) data**: descriptions in tables (names, population, crop yields).

## How GIS works
- Data are stored in **layers** (e.g. roads, rivers, soils, settlements) which can be **overlaid** to show relationships, e.g. finding the best site for a school or a dam.
- Functions: **data capture and input → storage → manipulation and analysis (overlay, buffering, measurement) → output and display (maps, charts, reports)**.

## Uses (applications) of GIS
- **Urban and regional planning**, site selection; **environmental monitoring** (deforestation, erosion, flooding, desertification); **agriculture** (land suitability, crop monitoring); **disaster management** (flood mapping, early warning); **transport** (route planning, navigation); **census and elections** (mapping enumeration areas); **health** (mapping disease outbreaks); **natural resource management** (minerals, forests, water); **security and military**.

## Advantages and problems
- **Advantages**: handles large amounts of data quickly; maps are easily **updated**; accurate analysis; data can be shared.
- **Problems in Nigeria/West Africa**: **high cost** of equipment and software, **shortage of trained personnel**, **poor power supply**, poor internet, lack of up-to-date data.

## Remote sensing in more detail
- **Passive remote sensing** records **sunlight reflected** from the earth (ordinary satellite photographs); **active remote sensing** sends out its own energy and records the return, e.g. **radar** and **LiDAR**, which work at night and through cloud.
- **Resolution** is the size of the smallest object an image can show: high-resolution images show houses and roads; low-resolution images cover large regions such as weather systems.
- **Aerial photographs** may be **vertical** (taken straight down — like a map) or **oblique** (taken at an angle — show the sides of hills and buildings).

## GIS compared with paper maps
- A paper map is **fixed**; a GIS map can be **zoomed, updated and queried** ("show all schools within 2 km of a river").
- GIS can **combine many layers** at once, measure distances and areas automatically and produce new maps quickly.

## GIS and satellites in Nigeria
- Nigeria's space agency, the **National Space Research and Development Agency (NASRDA)**, has launched earth-observation satellites such as **NigeriaSat-1 (2003)** and **NigeriaSat-2 and NigeriaSat-X (2011)**, used for mapping, agriculture, disaster monitoring and security.
- GIS is used by the **National Population Commission** (census mapping), **INEC** (polling units), the **Office of the Surveyor-General**, town planners and oil companies.

## Global Positioning System (GPS)
- GPS uses a network of satellites; a receiver needs signals from **at least four satellites** to fix its position. Uses: **navigation in cars, ships and aircraft, mobile phone maps, surveying, tracking vehicles and animals, and locating places for emergency services**.

## Common traps
- GIS is a **computer-based** system for **spatial (location-linked)** data.
- **Remote sensing** = information from satellites and aerial photographs; **GPS** = exact location.
- **Vector** = points, lines, polygons; **raster** = grid of cells.

## Quick revision
- Meaning and components of GIS.
- Data sources: remote sensing, GPS, surveys, maps.
- Vector and raster data; layers and overlay.
- Uses and problems of GIS.

=== Easy ways to remember ===
## In one minute
- **GIS = computer + maps + data about places.**
- **Components: Hardware, Software, Data, People, Methods.**
- **Remote sensing = from a distance; GPS = exact position.**

=== Step: What GIS is ===
## Maps on computers 🧠 "Where plus what"
- GIS captures, stores, analyses and displays data linked to places on earth.
- It links location (maps) with attributes (population, soil, rainfall).
- Components: hardware, software, data, people and methods.
- Data are kept in layers that can be overlaid.

=== Step: Where the data come from ===
## Data sources 🧠 "Satellite, Plane, GPS, Field"
- Remote sensing: satellite images and aerial photographs.
- GPS gives exact latitude, longitude and height.
- Field surveys, old maps and census records are digitised.
- Vector data are points, lines and polygons; raster data are grids of cells.

=== Step: Using GIS ===
## Applications 🧠 "Plan, Watch, Farm, Rescue"
- Planning towns, roads and sites for schools or dams.
- Monitoring erosion, deforestation, floods and desertification.
- Agriculture, health mapping, census and elections, security.
- Problems: high cost, few trained staff, poor power and internet.

## Quick summary
- Meaning and components of GIS.
- Data sources and types.
- Uses and problems.
"""
