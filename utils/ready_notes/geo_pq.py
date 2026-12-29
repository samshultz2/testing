"""Geography: real past questions from the question bank, worked step by step
(PQ, put into each topic's notes) and the same kind of questions answered in
seconds (FAST, added to the Shortcuts tab). NEW holds a shortcut block for every
topic (Geography had none). One step per line; options are shuffled in the app,
so answers are given in words, never by letter."""

PQ = {}
FAST = {}
NEW = {}

# ---------------------------------------------------------------- practical geography
PQ['Maps'] = r"""
- JAMB 2026: A dot map is most suitable for showing ...
  - **Method:** one dot = a fixed number of things, placed where they are.
  - **Answer:** **population distribution**.
- JAMB 2015: All these are ways of showing relief on maps except ...
  - **Step 1:** relief methods: contours, spot heights, trigonometrical stations, layer tints, hachures, hill shading.
  - **Step 2:** a dot map shows how something is spread, not height.
  - **Answer:** **dot map**.
- JAMB 1988: The best technique for illustrating population density is the ...
  - **Answer:** **choropleth** map (areas shaded darker for higher density).
  - **Watch out:** **distribution** → dot map; **density** → choropleth.
"""

FAST['Maps'] = r"""
- ⚡ JAMB 2026: dot map → **population distribution**.
- ⚡ JAMB 2015: not a relief method → **dot map**.
- ⚡ JAMB 1988: population density → **choropleth**.
- ⚡ WAEC 2007: density maps show → **distribution of people**.
"""

NEW['Maps'] = r"""
## ⚡ Which map for which job?
- **Relief** → contours, spot heights, trig. stations, layer tints, hachures, hill shading.
- **Distribution** (where things are) → **dot map**. **Density** (how many per km²) → **choropleth**. **Movement** (flows) → **flow map**. Equal values → **isopleths** (isohyets, isotherms, isobars).
- Grid reference: "**Along the corridor, then up the stairs**": eastings first, then northings.
- 🧠 **Remember:** "**Dots for Distribution, Choropleth for Crowding (density), Flow lines for Flows.**"
"""

PQ['Scale and Measurement'] = r"""
- JAMB 2026: On a map of scale 1:50,000, what ground distance does 2 cm represent?
  - **Formula:** ground distance = map distance × scale denominator.
  - **Given:** map distance = 2 cm; scale = 1:50,000.
  - **Step 1:** 2 × 50,000 = 100,000 cm.
  - **Step 2:** 100,000 cm ÷ 100,000 = 1 km (100,000 cm = 1 km).
  - **Answer:** **1 km**.
- JAMB 2025: A map of scale 1:50,000 is reduced by half (length and width halved). What is the new scale?
  - **Step 1:** after halving, 1 cm on the new map stands for what 2 cm stood for before.
  - **Step 2:** new denominator = 50,000 × 2 = 100,000.
  - **Answer:** **1:100,000**.
  - **Watch out:** a smaller map has a **bigger** denominator. 1:25,000 would mean the map was **enlarged**.
- JAMB 2026: Closely spaced contour lines indicate a ...
  - **Answer:** **steep slope** (evenly spaced → even slope; wide apart → gentle).
- JAMB 2026: A bearing of 270° represents which direction?
  - **Answer:** **west** (0° N, 90° E, 180° S, 270° W).
"""

FAST['Scale and Measurement'] = r"""
- ⚡ JAMB 2026: 2 cm at 1:50,000 → 100,000 cm = **1 km**.
- ⚡ JAMB 2025: 1:50,000 map halved → **1:100,000**.
- ⚡ JAMB 2026: close contours → **steep slope**.
- ⚡ JAMB 2026: 270° → **west**.
- ⚡ JAMB 2023: evenly spaced contours → **even slope**.
"""

NEW['Scale and Measurement'] = r"""
## ⚡ Scale sums in one line
- **Ground = map × denominator**; then **÷ 100,000** to turn cm into km.
- 1:50,000 → **2 cm = 1 km**; 1:100,000 → **1 cm = 1 km**; 1:25,000 → **4 cm = 1 km**.
- Map **reduced** → denominator **up**; map **enlarged** → denominator **down**. Area changes by the square (half the length → a quarter of the area).
- Gradient = vertical interval ÷ horizontal equivalent (same units); "1 in 20" is steeper than "1 in 50".
- 🧠 **Remember:** "**Never Eat Soggy Wheat**": N 0°, E 90°, S 180°, W 270° clockwise.
"""

PQ['Map Reading and Interpretation'] = r"""
- JAMB 2010: On a topographical map, V-shaped contours pointing upslope indicate a ...
  - **Step 1:** read the heights on the contours to see which way is uphill.
  - **Step 2:** the V points towards **higher** ground for a valley and towards **lower** ground for a spur.
  - **Step 3:** here the V points upslope.
  - **Answer:** **valley**.
- JAMB 2026: The northings on a map are numbered from ...
  - **Answer:** **south to north** (eastings: west to east).
- JAMB 1995: The difference in height between the highest and lowest points in an area is its ...
  - **Answer:** **relative relief**.
- JAMB 2006: Which feature affects inter-visibility between two settlements?
  - **Answer:** **a high hill** between them blocks the line of sight.
- JAMB 1985: The feature a road uses to cross a floodplain is ...
  - **Answer:** **an embankment**.
"""

FAST['Map Reading and Interpretation'] = r"""
- ⚡ JAMB 2010: V-contours pointing upslope → **valley**.
- ⚡ JAMB 2026: northings → **south to north**.
- ⚡ JAMB 1995: highest minus lowest → **relative relief**.
- ⚡ JAMB 2006: blocks inter-visibility → **high hill**.
"""

NEW['Map Reading and Interpretation'] = r"""
## ⚡ Read the contours
- V pointing **uphill** → **valley**; V pointing **downhill** → **spur**.
- Close together → steep; far apart → gentle; closed rings rising inwards → hill; rings with a depression mark → basin.
- Two hills with a low dip between → **col / saddle**; flat top with steep sides → **plateau / mesa**.
- Inter-visibility: draw a section; any higher ground between the points blocks the view.
- 🧠 **Remember:** "**Valleys point to the hills they came from.**"
"""

PQ['Interpretation of Statistical Data'] = r"""
- JAMB 2019: A pie chart shows how 25,000 workers in a town are shared. Petroleum has 172.8°. How many workers are in petroleum?
  - **Formula:** number = (angle ÷ 360°) × total.
  - **Given:** angle = 172.8°; total = 25,000.
  - **Step 1:** 172.8 ÷ 360 = 0.48.
  - **Step 2:** 0.48 × 25,000 = 12,000.
  - **Answer:** **12,000 workers**.
- WAEC 2021: A station's temperatures run from 16 °C (January) to 30 °C (August). What is its annual range of temperature?
  - **Formula:** range = highest monthly mean − lowest monthly mean.
  - **Step 1:** highest = 30 °C; lowest = 16 °C.
  - **Step 2:** 30 − 16 = 14.
  - **Answer:** **14 °C**.
- WAEC 2021: The same station's rainfall peaks in June and again in October. This means it has ...
  - **Answer:** **a double maximum of rainfall** (two peaks).
- JAMB 2024: Which is not true of a pie chart?
  - **Answer:** **data with very wide extremes can be shown conveniently on it** (tiny shares become slivers).
"""

FAST['Interpretation of Statistical Data'] = r"""
- ⚡ JAMB 2019: 172.8° of 25,000 → 0.48 × 25,000 = **12,000**.
- ⚡ WAEC 2021: 30 °C − 16 °C → range **14 °C**.
- ⚡ WAEC 2021: two rainfall peaks → **double maximum**.
- ⚡ JAMB 2020: cattle in each northern state → **dot map**.
- ⚡ JAMB 2022: not a graph → **census report** (a table).
"""

NEW['Interpretation of Statistical Data'] = r"""
## ⚡ Climate-table sums
- **Annual range** = hottest month − coldest month. **Mean annual temperature** = sum of 12 months ÷ 12.
- **Annual rainfall** = **sum** of the 12 months (never the average).
- Pie chart: angle = (value ÷ total) × 360°; value = (angle ÷ 360°) × total.
- Climate clues: hot all year + rain all year → **equatorial**; dry winter, wet summer → **tropical continental (savanna)**; winter rain → **Mediterranean**.
- 🧠 **Remember:** "**Range = Rich minus Poor month; Rainfall = Pile them all up.**"
"""

PQ['Elementary Surveying'] = r"""
- JAMB 2026: In chain surveying, the main purpose of ranging poles is to ...
  - **Answer:** **mark straight lines** (and stations).
- JAMB 2022: Which instrument sets out lines at right angles to the main chain line?
  - **Answer:** **optical square** (or cross staff).
- JAMB 2025: The main use of the Abney level is to find the ...
  - **Answer:** **angle of inclination** (slope).
- JAMB 2022: When the end of a closed traverse fails to fall on the starting point, it is the ...
  - **Answer:** **error of closure**.
- JAMB 2020: Which is not a precaution in a compass traverse?
  - **Step 1:** the compass must be read **level**, away from iron (cars, fences, keys).
  - **Step 2:** holding it **vertically** would stop the needle swinging freely.
  - **Answer:** **"the compass must be held vertically"** is not a precaution.
"""

FAST['Elementary Surveying'] = r"""
- ⚡ JAMB 2026: ranging poles → **mark straight lines**.
- ⚡ JAMB 2022: right angles to the chain line → **optical square**.
- ⚡ JAMB 2025: Abney level → **angle of slope**.
- ⚡ JAMB 2022: traverse does not close → **error of closure**.
- ⚡ JAMB 2025: chain survey's advantage → **more accurate**.
"""

NEW['Elementary Surveying'] = r"""
## ⚡ Instrument by job
- **Chain / tape** → distance. **Ranging poles** → mark lines. **Arrows / pegs** → mark chain lengths. **Optical square / cross staff** → right-angle offsets.
- **Prismatic compass** → bearings. **Plane table + alidade** → draws the map in the field. **Abney level / clinometer** → slope angle. **Dumpy level + staff** → heights.
- Chain survey → small, open, flat areas, accurate. Compass traverse → large areas, but needles are disturbed by iron.
- 🧠 **Remember:** "**Chain for Length, Compass for Direction, Abney for Angle.**"
"""

PQ['Geographic Information System (GIS)'] = r"""
- JAMB 2022: What does GIS stand for?
  - **Answer:** **Geographic Information System**.
- JAMB 2021: Geo-referencing in GIS means ...
  - **Answer:** **assigning spatial locations (coordinates) to data**.
- JAMB 2021: A device for transferring information from a paper (analogue) map into a computer is a ...
  - **Step 1:** the paper map must become digital data.
  - **Step 2:** a digitiser traces the map's points and lines into the computer.
  - **Answer:** **digitiser** (a scanner is another input device).
- JAMB 2020: Which is not a use of GIS?
  - **Answer:** **funds mismanagement** (uses: planning, disaster management, resource mapping, routing).
"""

FAST['Geographic Information System (GIS)'] = r"""
- ⚡ JAMB 2022: GIS → **Geographic Information System**.
- ⚡ JAMB 2021: geo-referencing → **giving data a location**.
- ⚡ JAMB 2021: paper map into computer → **digitiser**.
- ⚡ JAMB 2020: not a GIS use → **funds mismanagement**.
"""

NEW['Geographic Information System (GIS)'] = r"""
## ⚡ GIS in four words
- Components: **hardware, software, data, people (and methods)**.
- Data types: **vector** (points, lines, polygons) and **raster** (grid of cells, like satellite images).
- Input: **digitiser, scanner, GPS, remote sensing (satellites)**. Output: maps, tables, reports.
- Nigeria's satellites: **NigeriaSat-1, NigeriaSat-2, NigeriaSat-X**, run by NASRDA.
- 🧠 **Remember:** "**Have Some Data, People**": Hardware, Software, Data, People.
"""

# ---------------------------------------------------------------- physical geography
PQ['The Earth as a Planet'] = r"""
- JAMB 2025: Which phenomenon is not directly related to the rotation of the earth?
  - **Step 1:** rotation (24 hours) gives day and night, the deflection of winds, tides' timing and time differences.
  - **Step 2:** seasons come from **revolution** with the tilted axis.
  - **Answer:** **seasonal changes**.
- JAMB 2025: A year is about 365¼ days because that is the time it takes ...
  - **Answer:** **the earth to revolve once round the sun**.
- JAMB 2025: On 21 March, all towns in the southern hemisphere have ...
  - **Answer:** **equal length of day and night** (equinox: the sun is overhead at the equator).
- JAMB 2026: The earth's shape is best described as a ...
  - **Answer:** **geoid** (flattened at the poles, bulging at the equator).
- JAMB 2026: The Prime Meridian passes through ...
  - **Answer:** **Greenwich** (0° longitude).
"""

FAST['The Earth as a Planet'] = r"""
- ⚡ JAMB 2025: not caused by rotation → **seasons** (revolution).
- ⚡ JAMB 2025: 365¼ days → **one revolution**.
- ⚡ JAMB 2025: 21 March → **equal day and night** (equinox).
- ⚡ JAMB 2026: earth's shape → **geoid**.
- ⚡ JAMB 2026: Prime Meridian → **Greenwich**.
"""

NEW['The Earth as a Planet'] = r"""
## ⚡ Rotation or revolution? Time sums
- **Rotation** (24 h, west to east) → day and night, time differences, deflection of winds and currents.
- **Revolution** (365¼ days) → **seasons**, changing day length, equinoxes and solstices.
- **15° = 1 hour; 1° = 4 minutes**. East is **ahead** (add time), west is **behind** (subtract).
- 21 March and 23 September → **equinoxes**; 21 June → sun over **Cancer**; 22 December → sun over **Capricorn**.
- 🧠 **Remember:** "**East is Early (ahead), West is Waiting (behind).**"
"""

PQ["The Earth's Crust"] = r"""
- JAMB 2026: Which rock type is formed from the cooling of molten magma?
  - **Answer:** **igneous** rock (granite, basalt).
- JAMB 2025: How were the major mountain belts of the world produced?
  - **Answer:** **by folding** (Alps, Andes, Himalayas, Rockies, Atlas).
- JAMB 2025: Which landform is associated with parallel faulting?
  - **Step 1:** two parallel faults cut the crust.
  - **Step 2:** if the middle block sinks, a long trough forms; if it rises, a block mountain (horst) forms.
  - **Answer:** **rift valley**.
- JAMB 2025: Smooth oval hills made of boulder clay or glacial sands and gravels are ...
  - **Answer:** **drumlins**.
- JAMB 2025: Rock that can hold underground water is ...
  - **Answer:** **permeable** (porous) rock, such as sandstone and chalk.
"""

FAST["The Earth's Crust"] = r"""
- ⚡ JAMB 2026: cooled magma → **igneous**.
- ⚡ JAMB 2025: great mountain belts → **folding**.
- ⚡ JAMB 2025: parallel faults → **rift valley**.
- ⚡ JAMB 2025: oval glacial hills → **drumlins**.
- ⚡ JAMB 2026: highest mountain in Africa → **Kilimanjaro**.
"""

NEW["The Earth's Crust"] = r"""
## ⚡ Rock and mountain by origin
- **Igneous** → cooled magma (granite, basalt). **Sedimentary** → layers (sandstone, limestone, clay, coal). **Metamorphic** → changed by heat or pressure (limestone → **marble**, clay/shale → **slate**, sandstone → **quartzite**, granite → **gneiss**).
- **Fold** mountains → Alps, Andes, Himalayas, Atlas. **Block** mountains (faulting) → Vosges, Black Forest, Ruwenzori. **Volcanic** → Kilimanjaro, Cameroon, Fuji. **Residual** → Jos Plateau remnants, inselbergs.
- 🧠 **Remember:** "**Limestone Marries Marble, Clay Sleeps as Slate, Sand Quits as Quartzite.**"
"""

PQ['Volcanism and Earthquakes'] = r"""
- JAMB 2024: Sills, dykes and batholiths are examples of ...
  - **Answer:** **intrusive volcanic landforms** (magma cooled inside the crust).
- WAEC 2024: An intrusion of thick acid lava that pushes the overlying beds into a dome forms a ...
  - **Answer:** **laccolith**.
- WAEC 2023: Volcanoes that have not erupted for a long time but may erupt in future are ...
  - **Step 1:** erupts often → active.
  - **Step 2:** will never erupt again → extinct.
  - **Step 3:** quiet now but may erupt again → "sleeping".
  - **Answer:** **dormant**.
- WAEC 2022: Layers of ash and cinders alternating with lava, a broad base and steep slopes, describe a ...
  - **Answer:** **composite cone** (for example, Mount Fuji, Kilimanjaro).
- JAMB 2024: A geyser is best described as a ...
  - **Answer:** **fountain of superheated steam and hot water**.
"""

FAST['Volcanism and Earthquakes'] = r"""
- ⚡ JAMB 2024: sills, dykes, batholiths → **intrusive**.
- ⚡ WAEC 2024: dome of acid lava pushing beds up → **laccolith**.
- ⚡ WAEC 2023: may erupt again → **dormant**.
- ⚡ WAEC 2022: ash and lava layers → **composite cone**.
- ⚡ JAMB 2023: crater lakes → **extinct volcanoes**.
"""

NEW['Volcanism and Earthquakes'] = r"""
## ⚡ Intrusive or extrusive?
- **Intrusive** (inside) → **batholith** (huge, deep), **laccolith** (dome), **sill** (along the beds, horizontal), **dyke** (across the beds, vertical), **lopolith** (saucer).
- **Extrusive** (surface) → lava plateau, ash/cinder cone, composite cone, shield (basic lava, gentle), acid lava dome (steep), crater, caldera, geyser, hot spring.
- Earthquakes: **focus** (underground) and **epicentre** (surface above it); measured by the **seismograph**, size on the **Richter scale**.
- 🧠 **Remember:** "**Sills Sleep (lie flat), Dykes Dive (stand upright).**"
"""

PQ['Denudation Processes in the Tropics'] = r"""
- JAMB 2025: Two factors that promote rapid chemical weathering in the tropics are ...
  - **Step 1:** chemical reactions go faster when it is warm.
  - **Step 2:** water is needed for solution, oxidation and hydrolysis.
  - **Answer:** **high temperature and high humidity**.
- JAMB 2025: Which is not a process of chemical weathering?
  - **Answer:** **frost action** (it is physical: water freezes and expands in cracks).
- JAMB 2026: The process by which rocks are broken down in their original position is ...
  - **Answer:** **weathering** (erosion moves the material away).
- JAMB 2025: Which is a wind-deposited landform?
  - **Answer:** **loess** (fine wind-blown dust).
- JAMB 2025: A typical landform of marine erosion is a ...
  - **Answer:** **stack** (headland → cave → arch → stack → stump).
"""

FAST['Denudation Processes in the Tropics'] = r"""
- ⚡ JAMB 2025: fast chemical weathering → **heat and humidity**.
- ⚡ JAMB 2025: not chemical → **frost action**.
- ⚡ JAMB 2026: breaking in place → **weathering**.
- ⚡ JAMB 2025: wind deposit → **loess**.
- ⚡ JAMB 2026: main agent in deserts → **wind**.
"""

NEW['Denudation Processes in the Tropics'] = r"""
## ⚡ Denudation = weathering + mass movement + erosion
- **Physical** weathering → exfoliation (heat and cold), frost action, block disintegration. **Chemical** → solution (carbonation), oxidation, hydrolysis, hydration. **Biological** → roots, burrowing animals.
- Wave erosion: **hydraulic action, corrasion (abrasion), attrition, solution**.
- Coastal sequence: "**Cave, Arch, Stack, Stump**".
- Wind erosion: **deflation** (blows away) and **abrasion** (sand-blasting) → zeugen, yardangs, mushroom rocks; deposition → **dunes (barchans), loess**.
- 🧠 **Remember:** "**Weathering Waits (in place), Erosion Escapes (moves away).**"
"""

PQ['Water Bodies'] = r"""
- JAMB 2026: An ox-bow lake is formed by ...
  - **Step 1:** a meander bends more and more as the outer bank is eroded.
  - **Step 2:** in a flood, the river cuts straight across the narrow neck.
  - **Step 3:** the old loop is sealed off by deposits.
  - **Answer:** **a river meander being cut off**.
- JAMB 2025: Which lake owes its origin mainly to faulting?
  - **Answer:** **Lake Malawi** (in the Great Rift Valley; also Tanganyika).
- JAMB 2025: Which current has a warming influence on the coast it flows along?
  - **Answer:** **the Mozambique current** (it comes from the equator).
- JAMB 2025: When a river's gradient changes from steep to gentle, its main activity becomes ...
  - **Answer:** **deposition** (it slows down and drops its load).
- JAMB 2026: The major river that drains the Chad Basin is ...
  - **Answer:** **River Chari**.
"""

FAST['Water Bodies'] = r"""
- ⚡ JAMB 2026: ox-bow lake → **cut-off meander**.
- ⚡ JAMB 2025: faulted lake → **Lake Malawi**.
- ⚡ JAMB 2025: warm current → **Mozambique**.
- ⚡ JAMB 2025: steep to gentle gradient → **deposition**.
- ⚡ JAMB 2026: drains the Chad Basin → **Chari**.
"""

NEW['Water Bodies'] = r"""
## ⚡ Warm or cold current? Lake by origin
- Africa's **cold** currents: **Canary** (north-west) and **Benguela** (south-west): they make the coasts dry (Sahara, Namib).
- Africa's **warm** currents: **Guinea** (Gulf of Guinea), **Mozambique** and **Agulhas** (east).
- Lakes: **tectonic / rift** (Malawi, Tanganyika); **crater** (in dead volcanoes); **ox-bow** (meander cut-off); **man-made** (Kainji, Volta, Nasser); **shallow basin** (Chad, Victoria).
- River stages: **youthful** (V-valleys, waterfalls), **mature** (meanders), **old** (ox-bows, levees, delta).
- 🧠 **Remember:** "**Cold Canary and Benguela make the Desert Coasts.**"
"""

PQ['Weather and Climate'] = r"""
- JAMB 2026: The layer of the atmosphere in which weather changes occur is the ...
  - **Answer:** **troposphere** (the lowest layer, up to about 12 km).
- JAMB 2025: Temperature is to isotherms as air pressure is to ...
  - **Answer:** **isobars**.
- JAMB 2026: Lines joining places of equal rainfall are ...
  - **Answer:** **isohyets**.
- JAMB 2025: The climate of coastal lands next to cool ocean currents has ...
  - **Step 1:** a cold current cools the air above it.
  - **Step 2:** cool air holds little moisture, and onshore winds warm up over land and do not drop rain.
  - **Answer:** **very little rain in any season** (Namib, Atacama, western Sahara).
- JAMB 2026: Which climate has high temperature and rainfall all year?
  - **Answer:** **equatorial** climate.
"""

FAST['Weather and Climate'] = r"""
- ⚡ JAMB 2026: weather layer → **troposphere**.
- ⚡ JAMB 2025: equal pressure → **isobars**; JAMB 2026: equal rain → **isohyets**.
- ⚡ JAMB 2025: coast by a cold current → **little rain**.
- ⚡ JAMB 2026: hot and wet all year → **equatorial**.
- ⚡ JAMB 2025: heaviest rainfall → **Freetown**.
"""

NEW['Weather and Climate'] = r"""
## ⚡ Iso-lines and instruments
- **Isotherm** → temperature; **isobar** → pressure; **isohyet** → rainfall; **isohel** → sunshine; **isoneph** → cloud.
- Instruments: **thermometer** (Six's: max and min), **barometer** (pressure), **rain gauge**, **hygrometer** (humidity), **anemometer** (wind speed), **wind vane** (direction), **Campbell–Stokes recorder** (sunshine).
- Nigeria: **tropical maritime (south-west monsoon)** brings rain; **tropical continental (harmattan)** brings dry dusty air; they meet at the **ITD**.
- Atmosphere layers upward: "**The Strong Man Took Everything**": Troposphere, Stratosphere, Mesosphere, Thermosphere, Exosphere.
- 🧠 **Remember:** "**Hyets = rain (Hyetos is Greek for rain); bars = pressure (barometer).**"
"""

PQ['Vegetation'] = r"""
- JAMB 2026: The savanna vegetation of Nigeria is characterised by ...
  - **Answer:** **tall grasses and scattered trees**.
- JAMB 2026: Tropical rainforests are characterised by ...
  - **Answer:** **dense evergreen trees** (in layers, with many species).
- JAMB 2026: Lumbering in equatorial Africa is difficult mainly because of ...
  - **Step 1:** useful trees grow scattered among many other species.
  - **Step 2:** so loggers cannot cut large stands of one kind.
  - **Answer:** **the heterogeneous (mixed) nature of the forest species**.
- JAMB 2023: The dense evergreen equatorial forest of the Amazon basin is called ...
  - **Answer:** **selvas**.
- JAMB 2025: The vegetation of warm temperate eastern margins is ...
  - **Answer:** **mixed deciduous and coniferous forest**.
"""

FAST['Vegetation'] = r"""
- ⚡ JAMB 2026: Nigerian savanna → **tall grass, scattered trees**.
- ⚡ JAMB 2026: rainforest → **dense evergreen trees**.
- ⚡ JAMB 2026: hard to log → **mixed species**.
- ⚡ JAMB 2023: Amazon forest → **selvas**.
- ⚡ JAMB 2026: deforestation causes → **desert encroachment**.
"""

NEW['Vegetation'] = r"""
## ⚡ Grassland and forest names
- Grasslands: **savanna** (Africa), **campos** and **llanos** (South America), **pampas** (Argentina), **prairies** (North America), **steppes** (Eurasia), **veld** (South Africa), **downs** (Australia).
- Forests: **selvas** (Amazon rainforest), **taiga** (cold coniferous), Mediterranean evergreen scrub (**maquis**, **chaparral**).
- Rainforest: many species mixed together, tall evergreen trees in layers, buttress roots, climbers, little undergrowth.
- 🧠 **Remember:** "**Pampas and Prairies are the Plains of the Americas; Steppes Stretch across Russia; the Veld is in the Very south of Africa.**"
"""

PQ['Soils'] = r"""
- JAMB 2022: The lowest part of the soil profile is the ...
  - **Answer:** **bedrock** (parent rock below the C horizon).
- JAMB 2022: The water left in the soil after excess water has drained away is the ...
  - **Answer:** **field capacity**.
- JAMB 2019: The decomposition of organic matter into part of the soil is ...
  - **Answer:** **humification** (it forms humus).
- JAMB 2026: Laterite soil is mainly found in ...
  - **Answer:** **tropical regions with wet and dry seasons** (leaching leaves iron and aluminium oxides).
- JAMB 2022: The soil gains nitrogen in all the following ways except ...
  - **Step 1:** nitrogen-fixing bacteria, lightning and manure add nitrogen.
  - **Step 2:** denitrifying bacteria turn nitrates back into nitrogen gas, which escapes.
  - **Answer:** **denitrification**.
"""

FAST['Soils'] = r"""
- ⚡ JAMB 2022: bottom of the profile → **bedrock**.
- ⚡ JAMB 2022: water left after drainage → **field capacity**.
- ⚡ JAMB 2019: making humus → **humification**.
- ⚡ JAMB 2025: dark waterlogged valley soil → **hydromorphic**.
- ⚡ JAMB 2019: texture → **particle sizes**.
"""

NEW['Soils'] = r"""
## ⚡ Soil profile top to bottom
- **O** (organic litter) → **A** (topsoil, humus, eluviation: washed out) → **B** (subsoil, illuviation: washed in) → **C** (weathered parent rock) → **bedrock**.
- Soil-forming factors: "**ClORPT**": **Cl**imate, **O**rganisms, **R**elief, **P**arent rock, **T**ime.
- Kinds: **laterite** (tropics, leached, red), **podzol** (cold, leached, grey), **chernozem** (grassland, black, fertile), **hydromorphic** (waterlogged valley bottoms), **alluvial** (river floodplains).
- 🧠 **Remember:** "**Old Ants Build Cosy Burrows**": O, A, B, C, Bedrock.
"""

# ---------------------------------------------------------------- environment
PQ['Environmental Resources'] = r"""
- JAMB 2026: Which of these is a renewable resource?
  - **Answer:** **solar energy** (also wind, water, forests if replanted).
- JAMB 2026: Which is a non-renewable resource?
  - **Step 1:** renewable = replaced naturally as we use it (sun, wind, water, forests).
  - **Step 2:** crude oil took millions of years to form and is used up once burnt.
  - **Answer:** **crude oil**.
- JAMB 2024: Which African dam provides both irrigation water and hydro-electricity?
  - **Answer:** **Aswan High Dam** (Egypt, on the Nile).
- JAMB 2025 and 2024: An example of a fossil fuel is ...
  - **Answer:** **coal** (lignite is a low-grade coal).
- WAEC 2024: Which West African country is well known for diamonds?
  - **Answer:** **Sierra Leone**.
"""

FAST['Environmental Resources'] = r"""
- ⚡ JAMB 2026: renewable → **solar energy**.
- ⚡ JAMB 2026: non-renewable → **crude oil**.
- ⚡ JAMB 2024: irrigation and HEP → **Aswan High Dam**.
- ⚡ JAMB 2025: fossil fuel → **coal**; JAMB 2024: → **lignite**.
- ⚡ WAEC 2024: diamonds → **Sierra Leone**.
"""

NEW['Environmental Resources'] = r"""
## ⚡ Mineral and country
- West Africa: **Nigeria** → crude oil, tin (Jos), coal (Enugu), limestone; **Ghana** → gold, manganese, bauxite; **Sierra Leone** → diamonds, iron ore; **Liberia** → iron ore; **Guinea** → bauxite; **Niger** → uranium.
- Rest of Africa: **South Africa** → gold, diamonds; **Zambia / DR Congo** → copper ("Copperbelt"); **Libya, Algeria** → oil.
- Renewable → sun, wind, water, forests, fish (if managed). Non-renewable → coal, oil, gas, metals.
- 🧠 **Remember:** "**Ghana Glitters (gold), Sierra Sparkles (diamonds), Guinea's Bauxite Builds aluminium.**"
"""

PQ['Environmental Interaction'] = r"""
- JAMB 2024: The major source of power for most land ecosystems is ...
  - **Answer:** **solar energy**.
- WAEC 2024: The natural exchange of water between land, oceans and the atmosphere is the ...
  - **Answer:** **hydrological (water) cycle**.
- JAMB 2022: Which process removes carbon from the air?
  - **Answer:** **photosynthesis**.
- JAMB 2020: Which food chain is impossible?
  - **Step 1:** every chain must start with a green plant and move to the animal that eats it.
  - **Step 2:** a toad does not eat grass.
  - **Answer:** **grass → toad → grasshopper → rat**.
- JAMB 2026: Mining activities can lead to ...
  - **Answer:** **environmental degradation** (pits, spoil heaps, polluted water).
"""

FAST['Environmental Interaction'] = r"""
- ⚡ JAMB 2024: power of ecosystems → **sun**.
- ⚡ WAEC 2024: water cycling → **hydrological cycle**.
- ⚡ JAMB 2022: removes CO\(_2\) → **photosynthesis**.
- ⚡ JAMB 2020: impossible chain → **grass → toad...**
- ⚡ JAMB 2022: all of an organism's surroundings → **environment**.
"""

NEW['Environmental Interaction'] = r"""
## ⚡ Ecosystem in one line
- **Sun → producers (green plants) → herbivores → carnivores → decomposers** (back to the soil).
- Water cycle: **evaporation → condensation → precipitation → run-off / infiltration** → back to the sea.
- Man's harmful interactions: deforestation, mining, overgrazing, bush burning, pollution. Helpful ones: afforestation, irrigation, conservation, land reclamation.
- 🧠 **Remember:** "**Every Cloud Pours Rain**": Evaporation, Condensation, Precipitation, Run-off.
"""

PQ['Environmental Hazards'] = r"""
- JAMB 2026: Gas flaring in Nigeria is a major cause of ...
  - **Answer:** **air pollution** (and acid rain, heat around the flare sites).
- JAMB 2026: Flooding in the Niger Delta is mainly caused by ...
  - **Answer:** **high rainfall and low relief**.
- JAMB 2026: A major environmental hazard in the Sahel region of Nigeria is ...
  - **Answer:** **desertification**.
- JAMB 2025: A major environmental problem in heavily industrialised regions is ...
  - **Step 1:** factories burn coal and oil, giving off sulphur dioxide and nitrogen oxides.
  - **Step 2:** these dissolve in rainwater as acids.
  - **Answer:** **acid rain**.
- JAMB 2018: Which hazard would most directly result from deforestation?
  - **Answer:** **soil erosion**.
"""

FAST['Environmental Hazards'] = r"""
- ⚡ JAMB 2026: gas flaring → **air pollution**.
- ⚡ JAMB 2026: Niger Delta floods → **heavy rain, low land**.
- ⚡ JAMB 2026: Sahel hazard → **desertification**.
- ⚡ JAMB 2025: industrial regions → **acid rain**; urban floods → **blocked drains**.
- ⚡ JAMB 2018: deforestation leads to → **soil erosion**.
"""

NEW['Environmental Hazards'] = r"""
## ⚡ Hazard by region in Nigeria
- **North** (Sahel, Sudan) → desertification, drought, dust (harmattan).
- **South-East** → **gully erosion** (Anambra, Imo, Abia).
- **Niger Delta** → oil spills, gas flaring, flooding.
- **Cities** → urban flooding (blocked drains), waste, air and noise pollution.
- Global → **ozone depletion** (CFCs) and **global warming** (CO\(_2\), methane).
- 🧠 **Remember:** "**North Dries, East Gullies, Delta Spills, Cities Flood.**"
"""

PQ['Environmental Conservation'] = r"""
- JAMB 2022: A way of controlling soil erosion is ...
  - **Answer:** **contour ploughing** (ridges across the slope slow the run-off).
- WAEC 2021: A farming technique used for soil conservation is ...
  - **Answer:** **cover cropping**.
- JAMB 2026: Sustainable development means ...
  - **Answer:** **meeting present needs without compromising future generations**.
- JAMB 2019: The best way to stop a watershed from degrading is ...
  - **Step 1:** a watershed's slopes feed the rivers.
  - **Step 2:** a forest cover holds the soil and lets rain soak in slowly.
  - **Answer:** **forest reservation**.
- JAMB 2020: Which activity does not control soil erosion?
  - **Answer:** **deforestation** (it causes erosion).
"""

FAST['Environmental Conservation'] = r"""
- ⚡ JAMB 2022: control erosion → **contour ploughing**.
- ⚡ WAEC 2021: soil conservation farming → **cover cropping**.
- ⚡ JAMB 2026: sustainable development → **meet today's needs, save tomorrow's**.
- ⚡ JAMB 2019: protect a watershed → **forest reservation**.
- ⚡ JAMB 2026: benefit of afforestation → **conservation of the environment**.
"""

NEW['Environmental Conservation'] = r"""
## ⚡ Conserve the soil, forest and air
- Soil: **contour ploughing, terracing, cover crops, mulching, crop rotation, afforestation, shelter belts** (against desert winds).
- Forest and wildlife: **forest reserves, game reserves, national parks** (Yankari, Kainji Lake, Cross River, Old Oyo), afforestation, laws against poaching.
- Waste: **reduce, reuse, recycle**; sanitary landfill; incineration.
- Agencies: **NESREA**, Federal Ministry of Environment, **NEMA** (emergencies).
- 🧠 **Remember:** "**Contour, Cover, Crop-rotate, Terrace**": four ways to hold the soil.
"""

# ---------------------------------------------------------------- human geography
PQ['Population'] = r"""
- JAMB 2026: Population density refers to ...
  - **Formula:** density = population ÷ land area.
  - **Answer:** **the number of people per unit area of land** (per km²).
- JAMB 2026: Overpopulation occurs when ...
  - **Answer:** **the population exceeds the available resources**.
- JAMB 2025: Which factor must account for the rapid rise in world population in the twentieth century?
  - **Step 1:** growth = births − deaths.
  - **Step 2:** medicine, vaccines and clean water cut deaths sharply while births stayed high.
  - **Answer:** **death rates decreased rapidly**.
- JAMB 2025: On a world population map, which is not a low-density region?
  - **Answer:** **the Island of Java** (one of the most crowded places on earth).
- JAMB 2026: The movement of people from villages to towns is ...
  - **Answer:** **rural–urban migration**.
"""

FAST['Population'] = r"""
- ⚡ JAMB 2026: density → **people per km²**.
- ⚡ JAMB 2026: overpopulation → **people exceed resources**.
- ⚡ JAMB 2025: 20th-century boom → **falling death rates**.
- ⚡ JAMB 2025: densely peopled → **Java**.
- ⚡ JAMB 2026: rapid growth → **high birth rate**; effect → **pressure on amenities**.
"""

NEW['Population'] = r"""
## ⚡ Population sums and words
- **Density = population ÷ area**. **Natural increase = birth rate − death rate**. Growth rate (%) = (births − deaths) ÷ population × 100.
- **Under-population** → too few people for the resources; **optimum** → just right; **over-population** → too many.
- Pyramid: **broad base** → high birth rate (developing country); **narrow base** → low birth rate (developed).
- Migration pulls: jobs, amenities; pushes: poverty, war, drought.
- 🧠 **Remember:** "**Births Bring, Deaths Deduct, Migrants Move**": the three things that change population.
"""

PQ['Settlement'] = r"""
- JAMB 2026: A characteristic of a nucleated settlement is that ...
  - **Answer:** **buildings are grouped together** (around a market, water point or crossroads).
- JAMB 2026: Which factor is most responsible for linear settlements along rivers?
  - **Answer:** **transportation** (the river or road is the route).
- JAMB 2026: A characteristic of a conurbation is ...
  - **Answer:** **two or more towns merging** into one built-up area (for example, Lagos and its neighbours).
- JAMB 2025: Which of these towns is not a pre-colonial town?
  - **Step 1:** pre-colonial towns (Kano, Ibadan, Benin, Ile-Ife) grew before British rule.
  - **Step 2:** Enugu grew up around coal mining under colonial rule (about 1909 onwards).
  - **Answer:** **Enugu**.
- JAMB 2026: Urbanisation means ...
  - **Answer:** **growth in the size and number of towns and cities**.
"""

FAST['Settlement'] = r"""
- ⚡ JAMB 2026: grouped buildings → **nucleated**.
- ⚡ JAMB 2026: line along a river → **transport**.
- ⚡ JAMB 2026: merging towns → **conurbation**.
- ⚡ JAMB 2025: colonial, not pre-colonial → **Enugu**.
- ⚡ JAMB 2026: problem of urbanisation → **traffic congestion**.
"""

NEW['Settlement'] = r"""
## ⚡ Pattern, site, function
- Patterns: **nucleated** (grouped), **dispersed** (scattered farms), **linear** (along a road, river or coast), **ring / circular**.
- **Site** = the land the town stands on (hill, river crossing, spring). **Situation** = its position compared with the area around it.
- Functions: administrative (Abuja), mining (Jos, Enugu), port (Lagos, Port Harcourt), religious (Ile-Ife), commercial (Onitsha, Kano).
- Growth ladder: **hamlet → village → town → city → conurbation → megalopolis**.
- 🧠 **Remember:** "**Have Very Tall Cities Come Making Money**": Hamlet, Village, Town, City, Conurbation, Megalopolis.
"""

PQ['Selected Economic Activities'] = r"""
- JAMB 2026: Pastoral nomadism is best practised in the ...
  - **Step 1:** nomads need open grass for their herds and move with the seasons.
  - **Step 2:** the Sahel has grass but is too dry for settled farming, and has no tsetse fly to kill cattle.
  - **Answer:** **Sahel savanna**.
- JAMB 2026: Irrigation in the Nile Basin is possible mainly because of ...
  - **Answer:** **the River Nile and the Aswan Dam**.
- JAMB 2026: Plantation agriculture in East Africa is mainly practised in ...
  - **Answer:** **Kenya and Uganda** (tea, coffee, sisal).
- JAMB 2026: The main export crop of Ghana is ...
  - **Answer:** **cocoa**.
- JAMB 2026: Extracting raw materials from the earth is a ...
  - **Answer:** **primary activity** (manufacturing = secondary; services = tertiary).
"""

FAST['Selected Economic Activities'] = r"""
- ⚡ JAMB 2026: nomadic herding → **Sahel savanna**.
- ⚡ JAMB 2026: Nile irrigation → **Nile and Aswan Dam**.
- ⚡ JAMB 2026: East African plantations → **Kenya and Uganda**.
- ⚡ JAMB 2026: Ghana's main export → **cocoa**.
- ⚡ JAMB 2026: Sahara transport → **camel**.
"""

NEW['Selected Economic Activities'] = r"""
## ⚡ Crop, country, activity
- Cocoa → **Côte d'Ivoire, Ghana, Nigeria**; groundnuts → **Senegal, northern Nigeria**; tea and coffee → **Kenya**; cloves → **Tanzania (Zanzibar)**; cotton → **Egypt, Sudan**.
- Fishing grounds: cool waters and wide continental shelves (**Grand Banks, North Sea, Peru**).
- Activities: **primary** (extract), **secondary** (make), **tertiary** (serve), **quaternary** (information).
- 🧠 **Remember:** "**Cocoa Grows in Ghana, Groundnuts in the North, Tea on Kenya's Hills.**"
"""

# ---------------------------------------------------------------- regional geography
PQ['Broad Outline of Nigeria'] = r"""
- JAMB 2026: The major mineral mined on the Jos Plateau is ...
  - **Answer:** **tin** (and columbite).
- JAMB 2026: The longest river in Nigeria is the ...
  - **Answer:** **River Niger**.
- JAMB 2026: A major source of hydroelectric power in Nigeria is ...
  - **Answer:** **Kainji Dam** (also Jebba and Shiroro).
- JAMB 2025: Which purpose is not served by the Kainji Dam?
  - **Step 1:** Kainji gives electricity, a fishing lake, irrigation, navigation and research.
  - **Step 2:** it does not supply piped water to every home across Nigeria.
  - **Answer:** **water for domestic use all over Nigeria**.
- JAMB 2025: Which statement is not true of the Middle Belt of Nigeria?
  - **Answer:** **"it is the most densely populated part of Nigeria"** (it is thinly peopled).
"""

FAST['Broad Outline of Nigeria'] = r"""
- ⚡ JAMB 2026: Jos Plateau → **tin**.
- ⚡ JAMB 2026: longest river → **Niger**.
- ⚡ JAMB 2026: hydroelectric power → **Kainji**.
- ⚡ JAMB 2025: Middle Belt → **sparsely populated**.
- ⚡ JAMB 2026: most densely populated region → **South-East**.
"""

NEW['Broad Outline of Nigeria'] = r"""
## ⚡ Nigeria at a glance
- Location: about **4° N to 14° N**, **3° E to 15° E**; area about **923,768 km²**.
- Minerals: **tin and columbite** (Jos), **coal** (Enugu), **crude oil and gas** (Niger Delta), **limestone** (Ewekoro, Nkalagu), **iron ore** (Itakpe), **gold** (Zamfara, Osun).
- Dams: **Kainji, Jebba** (Niger), **Shiroro** (Kaduna).
- Densest: **South-East** and the Kano close-settled zone; thinnest: **Middle Belt**.
- 🧠 **Remember:** "**Jos has Tin, Enugu has Coal, the Delta has Oil.**"
"""

PQ['Economic and Human Geography of Nigeria'] = r"""
- JAMB 2024: The siting of the Ajaokuta iron and steel works is best explained by ...
  - **Step 1:** steel needs iron ore, coal (coke) and limestone, and transport.
  - **Step 2:** the iron ore comes from **Itakpe** and the coal from **Okaba and Orukpa**, both nearby.
  - **Answer:** **iron ore at Itakpe and coal at Orukpa and Okaba**.
- JAMB 2024: A major problem in agricultural development in Nigeria is ...
  - **Answer:** **insufficient storage facilities** (crops rot after harvest).
- JAMB 2023: The highest concentration of industries in Nigeria is found in the ...
  - **Answer:** **western zone** (Lagos–Ibadan–Ota).
- JAMB 2024: The Ogbunike Cave tourist centre is near ...
  - **Answer:** **Onitsha in Anambra State**.
- JAMB 2022: A reason for the large trade between Nigeria and developed countries is ...
  - **Answer:** **colonial ties**.
"""

FAST['Economic and Human Geography of Nigeria'] = r"""
- ⚡ JAMB 2024: Ajaokuta → **Itakpe ore, Okaba/Orukpa coal**.
- ⚡ JAMB 2024: farming problem → **poor storage**.
- ⚡ JAMB 2023: most industries → **western zone (Lagos)**.
- ⚡ JAMB 2024: Ogbunike Cave → **near Onitsha**.
- ⚡ JAMB 2026: export crop → **cocoa**.
"""

NEW['Economic and Human Geography of Nigeria'] = r"""
## ⚡ Industry and tourist site by place
- Steel: **Ajaokuta** (Kogi), **Aladja** (Delta). Refineries: **Port Harcourt (2), Warri, Kaduna**. Cement: **Ewekoro, Nkalagu, Obajana**.
- Industrial zones: **Lagos–Ota–Ibadan** (largest), Port Harcourt–Aba, Kano–Kaduna, Enugu–Onitsha.
- Tourist sites: **Yankari** (Bauchi), **Obudu Ranch** (Cross River), **Ogbunike Cave** (Anambra), **Olumo Rock** (Abeokuta), **Ikogosi warm spring** (Ekiti), **Osun Grove** (Osogbo).
- 🧠 **Remember:** "**Ajaokuta Asks Itakpe for iron and Okaba for coal.**"
"""

PQ['ECOWAS'] = r"""
- JAMB 2026: The headquarters of ECOWAS is in ...
  - **Answer:** **Abuja** (the Commission; formed in Lagos in 1975).
- JAMB 2026: ECOWAS was established mainly to ...
  - **Answer:** **encourage economic co-operation among member states**.
- JAMB 2024: All the following are members of ECOWAS except ...
  - **Answer:** **Cameroon** (it is in Central Africa).
- JAMB 2026: Which country is not a member of ECOWAS?
  - **Answer:** **South Africa**.
- JAMB 2025: Trade between West African countries is promoted mainly by ...
  - **Step 1:** colonial patterns tied each country's trade to Europe.
  - **Step 2:** only recent agreements (ECOWAS treaties, free movement) have pushed trade between neighbours.
  - **Answer:** **deliberate government policies in recent times**.
"""

FAST['ECOWAS'] = r"""
- ⚡ JAMB 2026: headquarters → **Abuja**.
- ⚡ JAMB 2026: aim → **economic co-operation**.
- ⚡ JAMB 2024: not a member → **Cameroon**; JAMB 2026: → **South Africa**.
- ⚡ JAMB 2025: what promotes West African trade → **deliberate policies**.
"""

NEW['ECOWAS'] = r"""
## ⚡ ECOWAS facts
- Formed **28 May 1975** by the **Treaty of Lagos**; headquarters (Commission) in **Abuja**; ECOWAS Bank in **Lomé**.
- Aims: economic integration, free movement of people, goods and services, a common market, peace (ECOMOG).
- Problems: different currencies (CFA vs others), poor roads, political instability, similar exports, loyalty to old colonial partners.
- Not members: Cameroon, Chad (Central Africa). **Mauritania** left in 2000; **Mali, Burkina Faso and Niger** left in January 2025.
- 🧠 **Remember:** "**Lagos Treaty 1975, Abuja HQ, Lomé Bank.**"
"""
