r"""Geography formula and fact sheet: every JAMB syllabus topic (the headings
match the coded topics in utils/ready_notes/geography.py PLAN). Each formula
says what its letters stand for; "⚡ Shortcut:" gives the fastest exam route
where one exists. Maths only in \( \) and \[ \].
"""

BODY = r"""
## Maps
- **Types of map:** topographical (relief, drainage, settlements) · atlas (small scale) · plans (very large scale) · thematic (one theme: rainfall, population)
- **Conventional signs:** show features such as roads, railways, rivers, churches, schools ⚡ Shortcut: blue = water, brown = relief (contours), green = vegetation, black/red = human features
- **Marginal information:** title, scale, key (legend), north arrow, grid, date
- **Relief shown by:** contours, spot heights, trigonometrical stations, hachures, layer colouring, hill shading

## Scale and Measurement
- **Representative fraction:** \( RF = \dfrac{\text{map distance}}{\text{ground distance}} \) (same units) ⚡ Where: RF is written 1 : \(n\), with \(n\) the number of ground units for 1 map unit ⚡ Shortcut: 1 : 50 000 → 1 cm = 0.5 km; divide the RF denominator by 100 000 to get km per cm
- **Ground distance:** \( \text{map distance} \times \text{RF denominator} \)
- **Area:** ground area \( = \text{map area} \times (\text{scale factor})^2 \) ⚡ Shortcut: at 1 : 50 000, 1 cm² on the map = \( 0.5^2 = 0.25 \) km²
- **Converting scales:** statement ("1 cm to 2 km") → RF 1 : 200 000 · larger scale = smaller denominator = more detail
- **Curved distances:** use thread or the edge of paper in short straight pieces

## Map Reading and Interpretation
- **Gradient:** \( \dfrac{\text{vertical interval (difference in height)}}{\text{horizontal equivalent (ground distance)}} \) in the same units, written as 1 : \(n\) ⚡ Where: vertical interval = difference in height between the two points; horizontal equivalent = the ground distance between them ⚡ Shortcut: height difference 100 m over 2 km → \( \tfrac{100}{2000} = 1 : 20 \)
- **Contours:** close together = steep slope · far apart = gentle · evenly spaced = uniform slope · V-shape pointing uphill = valley, pointing downhill = spur ⚡ Shortcut: the V of a river valley always points upstream (towards higher ground)
- **Intervisibility:** draw a section; a higher point in between blocks the view
- **Bearings:** measured clockwise from north (000°–360°) · back bearing \( = \) bearing \( \pm 180^\circ \) ⚡ Shortcut: if the bearing is under 180°, add 180; otherwise subtract 180
- **Grid references:** eastings first, then northings ("along the corridor, then up the stairs") · 6-figure references give tenths of a square
- **Vertical exaggeration:** \( \dfrac{\text{horizontal scale denominator}}{\text{vertical scale denominator}} \)

## Interpretation of Statistical Data
- **Graphs and charts:** line graph (changes over time) · bar graph (compare amounts) · pie chart (parts of a whole) · dot and choropleth maps (distribution, density) · flow maps (movement)
- **Pie chart angle:** \( \dfrac{\text{value}}{\text{total}} \times 360^\circ \)
- **Percentage:** \( \dfrac{\text{part}}{\text{total}} \times 100 \) · mean, median, mode, range for climate data ⚡ Shortcut: annual range of temperature = highest monthly mean − lowest monthly mean
- **Choropleth:** darker shading = higher value (density) · **isopleths:** lines joining equal values (isotherms, isohyets, isobars)

## Elementary Surveying
- **Chain survey:** measures distances with chains or tapes; offsets to features · for small, flat areas
- **Prismatic compass survey:** bearings and distances (traverses) · closing error shows accuracy
- **Plane table survey:** draws the map in the field by radiation, intersection, resection
- **Levelling:** finds height differences with a level and staff · ⚡ Shortcut: rise = backsight − foresight (positive rise means ground goes up)
- **Instruments:** chain, tape, ranging poles, arrows, compass, theodolite (angles), level, GPS

## Geographic Information System (GIS)
- **Definition:** a computer system that captures, stores, analyses and displays data linked to places on Earth
- **Components:** hardware, software, data, people, methods · data types: spatial (vector: points, lines, polygons; raster: grid cells) and attribute (description) ⚡ Shortcut: roads and rivers → lines (vector); satellite pictures → raster
- **Data sources:** remote sensing (satellites, aerial photographs), GPS, maps, surveys, census
- **Uses:** planning, disaster management, agriculture, mapping, military, transport, health

## The Earth as a Planet
- **Rotation:** 24 hours, west to east → day and night, deflection of winds and currents (Coriolis), time differences
- **Time and longitude:** \( 15^\circ = 1 \) hour, \( 1^\circ = 4 \) minutes ⚡ Shortcut: east gains, west loses — "East Is Ahead" (places east have a later time)
- **Time difference:** \( \text{difference in longitude} \times 4 \) minutes (same side: subtract longitudes; opposite sides of Greenwich: add them)
- **Revolution:** 365¼ days → seasons, varying day length, leap years · perihelion (3 Jan, nearest), aphelion (4 July, farthest)
- **Equinoxes:** 21 March and 23 September (sun overhead at the equator, equal day and night) · **solstices:** 21 June (over Tropic of Cancer, 23½°N) and 22 December (Tropic of Capricorn)
- **Shape and size:** oblate spheroid · equatorial circumference ≈ 40 000 km · 1° of latitude ≈ 111 km
- **Distance along a meridian:** \( \text{difference in latitude} \times 111 \) km · along a parallel: \( 111\cos(\text{latitude}) \) km per degree
- **Solar system:** sun and eight planets: Mercury, Venus, Earth, Mars, Jupiter, Saturn, Uranus, Neptune ⚡ Shortcut: "My Very Educated Mother Just Served Us Noodles"; Earth is the third planet

## The Earth's Crust
- **Structure:** crust (SIAL continental, SIMA oceanic) → mantle → outer core (liquid) → inner core (solid, nickel and iron) · Moho separates crust and mantle
- **Rocks:** igneous (cooled magma: granite intrusive, basalt extrusive) · sedimentary (layers: sandstone, limestone, coal, shale) · metamorphic (changed by heat and pressure) ⚡ Shortcut: limestone → marble, sandstone → quartzite, shale/clay → slate, granite → gneiss
- **Fossils** are found only in sedimentary rocks
- **Earth movements:** folding (compression: fold mountains such as the Alps, Himalayas, Atlas) · faulting (tension: rift valleys such as the East African Rift; compression: block mountains/horsts)
- **Plate tectonics:** divergent (constructive: mid-ocean ridges), convergent (destructive: trenches, fold mountains, volcanoes), transform (earthquakes, San Andreas)
- **Geological time:** Precambrian, Palaeozoic, Mesozoic, Cenozoic eras

## Volcanism and Earthquakes
- **Intrusive features:** batholith, laccolith, sill (horizontal), dyke (vertical), lopolith · **extrusive:** volcanoes, lava plateaus, geysers, hot springs
- **Volcano types:** active, dormant, extinct · shapes: cone (acid lava, steep), shield (basic lava, gentle) ⚡ Shortcut: acid lava is thick and explosive (steep cones); basic lava is runny (gentle shield volcanoes)
- **Examples:** Mt Cameroon (active, West Africa), Kilimanjaro, Vesuvius, Fuji · Jos Plateau has extinct volcanoes
- **Earthquakes:** focus (point underground), epicentre (surface point above it) · measured by the seismograph, Richter scale (magnitude: each step is 10 times bigger amplitude) and Mercalli scale (intensity)
- **Earthquake belts:** Pacific "Ring of Fire", Mid-Atlantic Ridge, Alpine–Himalayan belt

## Denudation Processes in the Tropics
- **Denudation** = weathering + mass wasting + erosion ⚡ Shortcut: weathering breaks rocks in place; erosion moves them
- **Weathering:** mechanical (exfoliation, block disintegration, frost action — common in deserts) · chemical (carbonation of limestone, oxidation, hydration, hydrolysis, solution — dominant in the humid tropics) · biological
- **Mass wasting:** soil creep (slow), landslides, mudflows, rock falls, slumping
- **Landforms:** inselbergs (granite domes: Zuma Rock, Olumo Rock, Idanre Hills) · tors · pediments · laterite crusts
- **River erosion:** hydraulic action, abrasion (corrasion), attrition, solution · **wind erosion:** deflation, abrasion → mushroom rocks (pedestals), yardangs, zeugens
- **River stages:** youth (V-valley, rapids, waterfalls, gorges) · maturity (meanders, flood plains) · old age (ox-bow lakes, levees, deltas, braided channels)
- **Karst (limestone) features:** sinkholes, caves, stalactites (hang from the roof) and stalagmites (grow up from the floor) ⚡ Shortcut: stalaCtites hold tight to the Ceiling; stalaGmites rise from the Ground

## Water Bodies
- **Hydrological cycle:** evaporation, transpiration, condensation, precipitation, run-off, infiltration
- **Oceans:** Pacific (largest and deepest), Atlantic, Indian, Southern, Arctic · ocean floor: continental shelf, slope, abyssal plain, trench, ridge
- **Ocean currents:** warm currents raise coastal temperatures and rainfall; cold currents cause desert coasts and fog (Canary, Benguela, Peru/Humboldt, Labrador) ⚡ Shortcut: cold currents flow on the WEST coasts of continents in the tropics (Benguela → Namib Desert, Peru → Atacama)
- **Warm currents:** Gulf Stream / North Atlantic Drift (warms western Europe), Guinea Current, Brazil, Kuroshio, Mozambique
- **Tides:** caused by the moon's and sun's pull · spring tides (sun, moon, Earth in line: new and full moon) · neap tides (at right angles: quarter moons)
- **Lakes:** tectonic (Tanganyika, Malawi), volcanic (crater lakes), glacial, man-made (Kainji, Volta) · Lake Chad (inland drainage)
- **Salinity:** about 35 parts per thousand on average; higher in enclosed seas with high evaporation (Dead Sea, Red Sea)

## Weather and Climate
- **Elements:** temperature, rainfall, humidity, pressure, wind, sunshine, cloud · instruments: thermometer (Six's max–min), rain gauge, hygrometer (wet and dry bulb), barometer, wind vane, anemometer, Campbell–Stokes sunshine recorder
- **Lapse rate:** temperature falls about \( 0.6^\circ\text{C} \) per 100 m (6 °C per 1 000 m) ⚡ Where: \(T_{\text{ground}}\) = temperature at the foot, \(h\) = height climbed in metres ⚡ Shortcut: temperature at height \(h\) \( \approx T_{\text{ground}} - 0.006h \) (\(h\) in metres)
- **Relative humidity:** \( \dfrac{\text{actual water vapour}}{\text{maximum it could hold at that temperature}} \times 100 \) ⚡ Shortcut: wet and dry bulb readings close together → high humidity
- **Mean daily temperature:** \( \dfrac{\max + \min}{2} \) · daily range = max − min · annual range = hottest month − coolest month
- **Rainfall types:** convectional (equatorial, afternoon storms) · relief/orographic (windward side wet, leeward rain shadow) · frontal/cyclonic (temperate)
- **Pressure belts and winds:** equatorial low (doldrums), subtropical highs (horse latitudes), trade winds blow towards the equator, westerlies, polar easterlies ⚡ Shortcut: winds blow from high to low pressure and are deflected right in the northern hemisphere, left in the southern (Ferrel's law)
- **West Africa:** the tropical maritime (south-west monsoon) air brings rain; the tropical continental (north-east trade, harmattan) air is dry and dusty; the Inter-Tropical Discontinuity (ITD) moves north in the wet season
- **Climate types (Köppen):** A tropical, B dry, C warm temperate, D cold, E polar · equatorial (rain all year, small temperature range) · savanna (wet and dry seasons) · Mediterranean (dry summers, wet winters)

## Vegetation
- **Tropical rainforest:** tall evergreen trees in layers, hardwoods (mahogany, iroko, obeche), buttress roots, lianas, epiphytes
- **Savanna:** grassland with scattered trees (baobab, shea, locust bean); trees are drought and fire resistant · in Nigeria, from south to north: Guinea → Sudan → Sahel savanna ⚡ Shortcut: rainfall falls northward, so vegetation goes forest → Guinea → Sudan → Sahel → desert
- **Mangrove / swamp forest:** along coasts and the Niger Delta; stilt roots, breathing roots
- **Desert:** xerophytes (cacti, thorny plants) with long roots, small or waxy leaves · **montane** vegetation on high plateaus (Jos, Obudu, Mambilla)
- **Temperate:** deciduous forest (shed leaves in winter), coniferous (taiga: softwoods), temperate grasslands (prairies, steppes, pampas, veld, downs) ⚡ Shortcut: grasslands — Prairies (N. America), Pampas (S. America), Steppes (Eurasia), Veld (S. Africa), Downs (Australia)

## Soils
- **Soil formation factors:** parent rock, climate, living things, relief, time ⚡ Shortcut: "CLORPT" — Climate, Organisms, Relief, Parent material, Time
- **Soil profile:** O (humus) → A (topsoil, leached) → B (subsoil, deposition) → C (weathered rock) → R (bedrock)
- **Tropical soils:** laterite (red, leached, iron and aluminium oxides) · loamy soils are best for farming (mix of sand, silt, clay)
- **Processes:** leaching (minerals washed down), laterisation, podsolisation (cool wet climates), calcification (dry climates)
- **Soil erosion:** sheet, rill, gully (Agulu-Nanka gullies in Anambra) · controlled by contour ploughing, terracing, cover crops, afforestation, mulching

## Environmental Resources
- **Types:** renewable (forest, water, solar, wind) and non-renewable (minerals, fossil fuels)
- **Nigeria's minerals:** crude oil and gas (Niger Delta) · coal (Enugu) · tin and columbite (Jos Plateau) · limestone (Ewekoro, Nkalagu, Sokoto, Gboko) · iron ore (Itakpe) · gold (Zamfara, Ilesha) · bitumen (Ondo) ⚡ Shortcut: Enugu = coal city; Jos = tin city
- **Water resources:** rivers for hydroelectric power (Kainji, Jebba, Shiroro on the Niger/Kaduna), irrigation, fishing, transport
- **Forest resources:** timber, fuelwood, medicinal plants; forest reserves

## Environmental Interaction
- **Ecosystem:** living (biotic) and non-living (abiotic) parts interacting · food chains: producers → consumers → decomposers
- **Human–environment interaction:** farming, mining, urbanisation, industry change the land; the environment sets limits (climate, relief, soils)
- **Land use:** agriculture, settlement, industry, transport, recreation ⚡ Shortcut: questions on "interaction" usually want both how people change the environment AND how the environment affects people
- **Energy flow:** about 10% passes from one level of a food chain to the next

## Environmental Hazards
- **Natural hazards:** floods, drought, desertification, earthquakes, volcanic eruptions, landslides, storms, wildfires
- **Human-caused:** soil erosion, deforestation, pollution (air, water, land, oil spills), global warming
- **Desertification in northern Nigeria:** caused by overgrazing, over-cultivation, deforestation for fuelwood, drought · controlled by shelterbelts (Great Green Wall), afforestation, controlled grazing ⚡ Shortcut: "the three overs" — overgrazing, over-cultivation, over-cutting
- **Flooding:** heavy rainfall, blocked drains, dam releases, building on flood plains
- **Gully erosion:** serious in south-east Nigeria on loose sandy soils

## Environmental Conservation
- **Methods:** afforestation and reforestation, game reserves and national parks, controlled grazing, recycling, pollution laws, environmental education
- **Nigerian national parks:** Kainji Lake, Yankari (game reserve), Cross River, Gashaka-Gumti (largest), Old Oyo, Chad Basin, Okomu, Kamuku
- **Agencies:** NESREA (environmental standards, replaced FEPA), Federal Ministry of Environment, NEMA (emergencies) ⚡ Shortcut: FEPA (1988) → NESREA (2007)
- **Sustainable development:** meet today's needs without harming future generations

## Population
- **Density:** \( \dfrac{\text{population}}{\text{area}} \) (people per km²) ⚡ Shortcut: density tells how crowded; distribution tells where people live
- **Growth rate:** \( \text{birth rate} - \text{death rate} \) (natural increase, per 1 000) + net migration · doubling time \( \approx \dfrac{70}{\text{growth rate \%}} \) ⚡ Where: growth rate is the yearly percentage increase ⚡ Shortcut: 3.5% growth doubles the population in about 20 years
- **Population pyramid:** broad base = high birth rate (developing country) · narrow base, wide top = ageing population (developed)
- **Migration:** push factors (poverty, war, drought) and pull factors (jobs, services) · rural–urban migration in Nigeria
- **Dense areas in Nigeria:** south-east (Igboland), south-west (Yorubaland), Kano and Sokoto close-settled zones · sparse: Middle Belt
- **Census problems:** illiteracy, poor funding, inaccessible areas, politics, religious and cultural barriers

## Settlement
- **Types:** rural (farming, small) and urban (non-farming jobs, large) · patterns: nucleated (clustered), dispersed (scattered), linear (along roads, rivers)
- **Site factors:** water supply, defence (hilltops: Idanre, Abeokuta's Olumo), dry point, fertile land, route centres
- **Functions:** administrative (Abuja), commercial (Lagos, Onitsha, Kano), industrial, port (Port Harcourt, Lagos), mining (Jos, Enugu), educational, religious
- **Urban hierarchy:** hamlet → village → town → city → conurbation/megacity · sphere of influence (the area a town serves)
- **Urban problems:** slums, traffic, unemployment, pollution, housing shortage, crime, flooding ⚡ Shortcut: the centre (CBD) has the highest land values and tallest buildings

## Selected Economic Activities
- **Types:** primary (farming, fishing, mining, lumbering) · secondary (manufacturing) · tertiary (services, trade, transport) · quaternary (information)
- **Agriculture:** subsistence, shifting cultivation, bush fallowing, plantation, mixed farming, nomadic herding (Fulani) · cash crops: cocoa (south-west), oil palm (south-east), groundnut and cotton (north), rubber (Mid-West)
- **Manufacturing location:** raw materials, power, market, labour, transport, capital, government policy ⚡ Shortcut: weight-losing raw materials → factory near the raw material (cement near limestone)
- **Transport:** road (most used in Nigeria), rail, water, air, pipeline · each has advantages of cost, speed, bulk
- **World trade and tourism:** visible and invisible exports; tourism needs attractions, access, accommodation

## Broad Outline of Nigeria
- **Location:** about latitudes 4°N–14°N and longitudes 3°E–15°E · area about 923 768 km² · neighbours: Benin (W), Niger (N), Chad (NE), Cameroon (E), Gulf of Guinea (S)
- **Relief:** coastal lowlands, Niger–Benue troughs, Jos Plateau (highest parts of central Nigeria), eastern highlands (Chappal Waddi, the highest point, about 2 419 m on the Mambilla area), Sokoto and Chad basins
- **Drainage:** River Niger (enters from Niger Republic), River Benue (joins at Lokoja, the confluence), Niger Delta · inland drainage into Lake Chad ⚡ Shortcut: Niger + Benue meet at Lokoja
- **Climate:** two seasons: wet (about April–October in the south, shorter northward) and dry (harmattan, November–March) · rainfall decreases from south to north
- **Political:** 36 states + the Federal Capital Territory (Abuja, capital since 1991) · 774 local government areas · six geopolitical zones

## Economic and Human Geography of Nigeria
- **Agriculture:** main employer · food crops: yam, cassava, maize, rice, millet, sorghum · cash crops as above · livestock mainly in the north (tsetse fly limits cattle in the south)
- **Mining and power:** oil (Niger Delta), gas (LNG at Bonny) · hydroelectric (Kainji, Jebba, Shiroro) · thermal power stations (Egbin, Afam)
- **Manufacturing centres:** Lagos, Kano, Kaduna, Port Harcourt, Aba, Onitsha · iron and steel: Ajaokuta, Aladja (Delta Steel)
- **Transport:** trunk roads, railways (Lagos–Kano, Port Harcourt–Maiduguri lines), seaports (Apapa, Onne, Warri, Calabar), international airports
- **Trade:** exports mostly crude oil; imports: machinery, manufactured goods, food · ⚡ Shortcut: oil brings most foreign exchange, but farming employs most people
- **Problems:** infrastructure, power supply, corruption, insecurity, rapid urbanisation

## ECOWAS
- **Formation:** Economic Community of West African States, Treaty of Lagos, 28 May 1975 · headquarters Abuja · revised treaty 1993
- **Members:** founded by 15 West African states · Cape Verde joined in 1977 · Mauritania left in 2000 · Mali, Burkina Faso and Niger left in January 2025 ⚡ Shortcut: 1975, Lagos treaty, Abuja headquarters
- **Aims:** economic integration, free movement of people and goods, common market, monetary union, peace and security (ECOMOG)
- **Organs:** Authority of Heads of State, Council of Ministers, Commission (formerly Secretariat), Community Court of Justice, Parliament, ECOWAS Bank for Investment and Development (EBID)
- **Problems:** political instability, language differences (English, French, Portuguese), different currencies, poor transport links, smuggling, dependence on former colonial powers
"""
