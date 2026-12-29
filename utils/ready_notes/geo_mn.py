"""Geography: memory lines (mnemonics, catchy phrases, short sentences) put at
the end of the full-notes section they help recall: {topic: {heading: md}}."""


def _r(*lines):
    return '\n'.join('- 🧠 **Remember:** ' + x for x in lines)


MN = {
    'Maps': {
        'Types of maps': _r('"**Large scale = Large detail, small area (1:25,000); Small scale = Small detail, large area (1:1,000,000).**"'),
        'Ways relief is shown on maps': _r(
            '"**Clever Students Take Lovely Hikes Happily**": Contours, Spot heights, Trigonometrical stations, Layer tints, Hachures, Hill shading.'),
        'Grid references': _r('"**Along the corridor, then up the stairs**": eastings first, northings second.'),
        'Latitude and longitude on maps': _r('"**LATitude is FLAT (runs east–west); LONGitude is LONG (runs pole to pole).**"'),
    },
    'Scale and Measurement': {
        'Kinds of scale': _r('"**Statement, Ratio (R.F.), Line (linear)**": "**S**ome **R**ulers **L**ie."'),
        'Measuring distance': _r('"**Map × denominator, then ÷ 100,000 for km.**"'),
        'Direction and bearing': _r(
            '"**Never Eat Soggy Wheat**": N, E, S, W clockwise at 0°, 90°, 180°, 270°.',
            'Bearings are read "**from North, Clockwise, in three figures**" (045°, not 45°).'),
        'Gradient': _r('"**Rise over Run**": vertical interval ÷ horizontal equivalent; the smaller the "n" in 1 in n, the steeper.'),
    },
    'Map Reading and Interpretation': {
        'Relief features from contours': _r(
            '"**Valleys point to the hills they came from; spurs point to the plains they run into.**"'),
        'Drainage': _r('"**Dendritic like a Tree, Trellis like a Garden fence, Radial like a Wheel.**"'),
        'Settlement and communication': _r('"**Roads follow valleys, towns sit at crossings.**"'),
    },
    'Interpretation of Statistical Data': {
        'Pie chart (divided circle)': _r('"**Share ÷ Total × 360**" for the angle; "**Angle ÷ 360 × Total**" for the number.'),
        'Simple statistics': _r('"**Range = Rich minus Poor; Mean = Share it out; Median = the Middle one; Mode = the Most common.**"'),
        'Choosing a method and its merits': _r('"**Pie for Parts, Bar for Bigger-or-smaller, Line for Change over time.**"'),
    },
    'Elementary Surveying': {
        'Chain survey': _r('"**Chain for Length, Poles for Lines, Optical square for Offsets.**"'),
        'Prismatic compass survey (compass traverse)': _r('"**Hold it Level, keep it from Iron**": cars, fences, keys spoil the reading.'),
        'Levelling and slope instruments': _r('"**Abney for Angles, Dumpy for Depth (heights).**"'),
    },
    'Geographic Information System (GIS)': {
        'Components of GIS': _r('"**Have Some Data, People**": Hardware, Software, Data, People.'),
        'Types of data': _r('"**Vector = Very sharp lines (points, lines, polygons); Raster = Rows of squares (cells, images).**"'),
        'Global Positioning System (GPS)': _r('"**GPS gives Position from Satellites**": at least four satellites fix a point.'),
    },
    'The Earth as a Planet': {
        'The solar system': _r('"**My Very Educated Mother Just Served Us Nuts**": Mercury, Venus, Earth, Mars, Jupiter, Saturn, Uranus, Neptune.'),
        'Rotation': _r('"**Rotation gives Day and night; it turns West to East.**"'),
        'Revolution': _r('"**Revolution brings the Seasons.**"'),
        'Longitude and time': _r('"**15° = 1 hour, 1° = 4 minutes; East is Early, West is Waiting.**"'),
        'Equinoxes and solstices': _r('"**March and September are Middle (equal day and night); June and December are the Extremes.**"'),
    },
    "The Earth's Crust": {
        'Structure of the earth': _r('"**Crust, Mantle, Outer core, Inner core**": "**C**ook **M**y **O**kra **I**nside."'),
        'Rocks: the three groups': _r(
            '"**Igneous = Ignited (fire, cooled magma); Sedimentary = Settled in layers; Metamorphic = Morphed (changed).**"'),
        'Types of mountains': _r('"**Fold, Block, Volcanic, Residual**": "**F**riendly **B**oys **V**isit **R**elatives."'),
        'Limestone (karst) regions': _r('"**Stalactites hang Tight from the ceiling; stalagmites Might reach up from the ground.**"'),
    },
    'Volcanism and Earthquakes': {
        'Intrusive features (magma cooling inside the crust)': _r(
            '"**Sills Sleep (flat), Dykes Dive (upright), Laccoliths Lift (domes), Batholiths are Big and Buried.**"'),
        'Kinds of volcanoes by activity': _r('"**Active Acts, Dormant Dozes, Extinct is Ended.**"'),
        'Earthquakes': _r('"**Focus is Far down, Epicentre is Exactly above it.**"'),
    },
    'Denudation Processes in the Tropics': {
        'Weathering': _r(
            'Chemical weathering: "**SOHH**": Solution (carbonation), Oxidation, Hydrolysis, Hydration.',
            '"**Weathering Waits in place; Erosion Escapes.**"'),
        'Coastal (wave) action': _r(
            '"**Happy Aunts Always Sing**": Hydraulic action, Abrasion (corrasion), Attrition, Solution (corrosion): the four ways waves erode.',
            '"**Cave, Arch, Stack, Stump**": a headland\'s life story.'),
        'Wind action (arid regions)': _r('"**Deflation Deletes (blows away), Abrasion Attacks (sand-blasts).**"'),
    },
    'Water Bodies': {
        'The hydrosphere and hydrological cycle': _r('"**Every Cloud Pours Rain**": Evaporation, Condensation, Precipitation, Run-off.'),
        'Ocean currents': _r(
            '"**Cold Canary and Benguela make the Desert Coasts; warm Guinea and Mozambique bring rain.**"'),
        'Rivers': _r('"**Young rivers Cut (V-valleys, falls); Mature rivers Curve (meanders); Old rivers Crawl (ox-bows, deltas).**"'),
        'Lakes': _r('"**Rift lakes are Long and Deep (Malawi, Tanganyika); basin lakes are Broad and Shallow (Chad, Victoria).**"'),
    },
    'Weather and Climate': {
        'The atmosphere': _r('"**The Strong Man Took Everything**": Troposphere, Stratosphere, Mesosphere, Thermosphere, Exosphere.'),
        'Pressure and winds': _r('"**Winds blow from High to Low, like water down a hill.**"'),
        'Clouds and rainfall': _r(
            'Rain types: "**CROF**": Convectional (hot afternoons), Relief (orographic: up the mountain), Frontal (cyclonic): "**C**ows **R**un **F**ast."'),
        'Air masses and Nigeria\'s climate': _r('"**South-west wind brings the Wet; north-east harmattan brings the Dust.**"'),
    },
    'Vegetation': {
        'Tropical rainforest (equatorial forest)': _r('"**Rainforest: Tall, Evergreen, Mixed, Layered**": "**TEML**".'),
        'Tropical savanna (grassland)': _r('"**Savanna = Grass with Scattered trees that survive fire and drought (baobab, shea).**"'),
        'Desert vegetation': _r('"**Desert plants Store water, Spike their leaves, Send roots deep.**"'),
        'Mediterranean vegetation': _r('"**Mediterranean plants have waxy leaves for dry Summers; rain comes in Winter.**"'),
    },
    'Soils': {
        'Soil formation': _r('"**ClORPT**": Climate, Organisms, Relief, Parent rock, Time.'),
        'The soil profile': _r('"**Old Ants Build Cosy Burrows**": O, A, B, C horizons, Bedrock.'),
        'Kinds of soils': _r('"**Laterite = Leached and red (tropics); Podzol = Pale and grey (cold); Chernozem = Charcoal black, Champion soil (grassland).**"'),
    },
    'Environmental Resources': {
        'Minerals of Africa and the world': _r('"**Ghana Glitters (gold), Sierra Sparkles (diamonds), Zambia is Copper-coloured.**"'),
        'Energy resources': _r('"**Sun, Wind and Water come back; Coal, Oil and Gas are gone once used.**"'),
        'Forest and timber resources': _r('"**Hardwoods from the Hot tropics (mahogany, iroko); softwoods from the cold north (pine).**"'),
    },
    'Environmental Interaction': {
        'Energy flow and food chains': _r('"**Sun → Plant → Plant-eater → Meat-eater → Decomposer**": energy falls about 90% at each step.'),
        'Cycles in the environment (environmental balance)': _r('"**Water, Carbon, Nitrogen**": the three cycles that keep the balance.'),
        'Human interaction with the environment': _r('"**Cut, Dig, Burn, Dump**": deforestation, mining, bush burning, waste.'),
    },
    'Environmental Hazards': {
        'Climatic hazards': _r('"**Drought Dries, Flood Floods, Desertification Spreads the sand.**"'),
        'Pollution': _r('"**Air, Water, Land, Noise**": "**A** **W**ise **L**ady **N**otices."'),
        'Ozone depletion and global warming': _r('"**CFCs Cut the ozone; CO\\(_2\\) Cooks the planet.**"'),
    },
    'Environmental Conservation': {
        'Soil conservation': _r('"**Contour, Cover, Crop-rotate, Terrace**": "**C**areful **C**ooks **C**hop **T**omatoes."'),
        'Forest and wildlife conservation': _r(
            'Nigeria\'s parks: "**Your Kind Cousin Owns Gardens**": Yankari, Kainji Lake, Cross River, Old Oyo, Gashaka-Gumti.'),
        'Waste management': _r('"**Reduce, Reuse, Recycle.**"'),
        'Desert encroachment control': _r('"**A Great Green Wall of trees stops the Sahara walking south.**"'),
    },
    'Population': {
        'Factors affecting population distribution': _r(
            '"**People like it Warm, Wet (but not too wet), Flat and Fertile, with jobs.**"'),
        'Population growth': _r('"**Births Bring, Deaths Deduct, Migrants Move.**"'),
        'Population structure': _r('"**Broad base = Babies (developing); narrow base = few babies (developed).**"'),
        'Migration': _r('"**Push from home, Pull to the town.**"'),
    },
    'Settlement': {
        'Settlement patterns': _r('"**Nucleated = Neighbours close; Dispersed = Distant; Linear = Lined up.**"'),
        'Site, situation and location': _r('"**Site = the Spot; Situation = the Surroundings.**"'),
        'Urbanisation': _r('"**Urbanisation brings Crowds, Cars and Slums**": congestion, traffic, shanty towns.'),
        'Conurbation and megalopolis': _r('"**Have Very Tall Cities Come Making Money**": Hamlet, Village, Town, City, Conurbation, Megalopolis.'),
    },
    'Selected Economic Activities': {
        'Agriculture': _r('"**Nomads Move, Shifting cultivators Shift, Plantations Plant one crop on a large estate.**"'),
        'Fishing': _r('"**Fish love Cold, Shallow, Plankton-rich water**": continental shelves and cool currents.'),
        'Mining': _r('"**Open-cast Opens the surface; Shaft mining Shoots down deep; Alluvial mining Washes river sand.**"'),
        'Manufacturing industry': _r('"**RAMPLC**": Raw materials, Accessibility, Market, Power, Labour, Capital decide where a factory goes.'),
    },
    'Broad Outline of Nigeria': {
        'Location and size': _r('"**4 to 14 North, 3 to 15 East, about 924,000 km².**"'),
        'Relief regions': _r('"**Lowlands on the coast and rivers, Highlands in the middle (Jos) and the east (Obudu, Mambilla).**"'),
        'Minerals and power': _r('"**Jos has Tin, Enugu has Coal, the Delta has Oil, Ewekoro has Limestone.**"'),
        'Drainage': _r('"**The Niger and Benue meet at Lokoja to make a Y.**"'),
    },
    'Economic and Human Geography of Nigeria': {
        'Agriculture': _r('"**Cocoa in the West, Oil palm in the East, Groundnuts and cotton in the North.**"'),
        'Manufacturing industry': _r('"**Ajaokuta Asks Itakpe for iron and Okaba for coal.**"'),
        'Tourism': _r('"**Yankari\'s Yawning warm spring, Obudu\'s cool Ranch, Olumo\'s Rock.**"'),
    },
    'ECOWAS': {
        'Formation': _r('"**Lagos Treaty 1975, Abuja HQ, Lomé Bank.**"'),
        'Aims and objectives': _r('"**Free Movement, Free Trade, Firm Peace.**"'),
        'Problems': _r('"**Currencies Clash, Roads are Rough, Politics is Shaky.**"'),
    },
}
