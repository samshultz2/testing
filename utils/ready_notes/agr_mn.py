"""Agricultural Science: memory lines (mnemonics, catchy phrases, short
sentences) put at the end of the full-notes section they help recall:
{topic: {heading: md}}."""


def _r(*lines):
    return '\n'.join('- 🧠 **Remember:** ' + x for x in lines)


MN = {
    'Meaning and Scope of Agriculture': {
        'Types of agriculture': _r('"**Subsistence = Survival; Commercial = Cash.**"'),
        'Branches of agriculture': _r('"**Crops, Creatures, Cash, Cutlasses, Canopies, Catfish**": agronomy, animal science, economics, engineering, forestry, fisheries.'),
        'Problems of agriculture in West Africa': _r('"**Poor Farmers Lack Credit, Tools and Roads**": poverty, fragmented land, credit, tools, roads.'),
    },
    'Importance of Agriculture': {
        'Main importance of agriculture': _r('"**FRIEND**": Food, Raw materials, Income, Employment, (National) foreign exchange, Development of industry.'),
        'Making agriculture attractive to young people': _r('"**Amenities, Machines, Money**": light and water in villages, tools that end drudgery, loans and good prices.'),
    },
    'Agricultural Ecology': {
        'Factors affecting agricultural production': _r('"**Biotic is Breathing (alive); Abiotic is Absent of life.**"'),
        'Vegetation zones of West Africa': _r('"**My Rich Grandma Sends Sweets**": Mangrove, Rainforest, Guinea savanna, Sudan savanna, Sahel (coast to north).'),
    },
    'Agricultural Genetics': {
        "Mendel's laws and crosses": _r('"**Aa × Aa → 3 : 1 to the eye, 1 : 2 : 1 in the genes.**"'),
        'Crop improvement': _r('"**I Select His Mutant Genes**": Introduction, Selection, Hybridization, Mutation, Genetic engineering.'),
        'Animal improvement': _r('"**In = in the family; Out = out of the family; Cross = across breeds.**"'),
    },
    'Farm Inputs': {
        'Fertilizer calculations': _r('"**Filler Fills the gap**": filler = bag − (N + P + K)% of the bag.'),
        'Safe use of agrochemicals': _r('"**Read, Wear, Wash, Lock**": read the label, wear protection, wash after, lock chemicals away.'),
    },
    'History of Agricultural Development in West Africa': {
        'Post-independence programmes in Nigeria': _r('"**OFN 1976 → Green Revolution 1980 → DFRRI 1986**": Feed, Green, Roads.'),
    },
    'Roles of Government and NGOs in Agricultural Development': {
        'Roles of government': _r('"**Money, Laws, Services**": the three ways government helps farmers.'),
        'Financial assistance to farmers': _r('"**Loans, Grants, Subsidies, Guarantees**": government gives; a tax takes.'),
    },
    'Rocks and Soil Formation': {
        'Rocks': _r('"**Igneous = Ignited; Sedimentary = Settled; Metamorphic = Morphed.**"'),
        'Weathering': _r('Chemical weathering: "**Hungry Hens Often Catch Snails**": Hydration, Hydrolysis, Oxidation, Carbonation, Solution.'),
        'Soil formation': _r('"**ClORPT**": Climate, Organisms, Relief, Parent rock, Time.'),
        'Physical properties': _r('"**45-25-25-5**": minerals, water, air, organic matter (% by volume).',
                                  '"**Sand Sheds water, Clay Clings to it, Loam is Lovely.**"'),
    },
    'Soil Water and Soil Conservation': {
        'Soil water': _r('"**Gravity Goes, Capillary Comes to the roots, Hygroscopic Holds on.**"'),
        'Irrigation': _r('"**Surface, Sprinkler, Drip, Sub-surface**": "**S**ome **S**hy **D**ucks **S**wim."'),
        'Soil conservation': _r('"**Terrace, Contour, Cover, Mulch**": "**T**he **C**ow **C**hews **M**aize."'),
    },
    'Soil Fertility': {
        'Plant nutrients': _r('"**N goes Up (leaves), P goes Down (roots), K goes All around (health and fruit).**"'),
        'Nutrient cycles': _r('"**Somonas Starts, Bacter finishes**": *Nitrosomonas* (ammonium → nitrite), then *Nitrobacter* (nitrite → nitrate).'),
        'Fertilizer calculations': _r('"**Fertilizer = Nutrient needed × 100 ÷ % in the bag.**"'),
    },
    'Land Preparation and Soil Tillage': {
        'Pre-planting operations': _r('"**Clever Students Plan Hard Revision**": Clearing, Stumping, Ploughing, Harrowing, Ridging.'),
        'Tillage': _r('"**Primary = Plough (deep); Secondary = Harrow (fine).**"'),
    },
    'Plant Forms and Functions': {
        'Classification of crops': _r('"**Monocots are Mostly grasses, palms and yams; Dicots are the beans and trees.**"'),
        'Physiological processes': _r('"**Photosynthesis Makes food, Respiration Releases energy, Transpiration Throws out water.**"'),
    },
    'Growth, Development and Reproduction': {
        'Sexual reproduction in plants': _r('"**Pollen Travels, then Fuses**": pollination comes before fertilization.'),
        'Plant hormones (growth regulators)': _r('"**Auxin Aims shoots at light, Gibberellin Grows tall, Cytokinin Cuts (divides) cells, Ethylene Eats into ripening.**"'),
    },
    'Plant Propagation Methods': {
        'Vegetative (asexual) propagation': _r('"**Cassava Cuts, Yam Sets, Plantain Suckers, Ginger Rhizomes, Citrus Buds.**"'),
        'Nursery practice': _r('"**Shade, Water, Harden, Transplant**": the nursery\'s four jobs.'),
    },
    'Cropping Systems, Planting Patterns and Plant Densities': {
        'Plant population (density)': _r('"**Hectare = Ten Thousand**": 1 ha = 10,000 m²; then divide by (row × plant spacing in metres).'),
        'Cropping systems': _r('"**Mixed is Messy, Inter is In rows, Rotation Takes turns.**"'),
    },
    'Crop Husbandry': {
        'Botanical names to know': _r('"**Zea Mays Maize, Oryza Rice, Arachis Groundnut, Manihot Cassava, Theobroma Cocoa, Elaeis Oil palm.**"'),
        'Legumes': _r('"**Legumes Leave nitrogen behind**": nodules with *Rhizobium*.'),
    },
    'Pasture and Forage Crops': {
        'Common pasture grasses': _r('"**Elephants Eat Pennisetum; Gamba is Andropogon; Guinea is Panicum; Bahama is Cynodon.**"'),
        'Common pasture legumes': _r('"**Cows Savour Pure Clover**": *Centrosema*, *Stylosanthes*, *Pueraria*, *Calopogonium*.'),
        'Conservation of forage': _r('"**Hay is Dried; Silage is Sealed and Soured.**"'),
    },
    'Floriculture': {
        'Hedges': _r('"**Hibiscus and Croton Hedge the House.**"'),
        'Lawns': _r('"**Carpet, Bahama, Paspalum**": *Axonopus*, *Cynodon*, *Paspalum* make lawns.'),
    },
    'Weeds': {
        'Dispersal of weed seeds': _r('"**Tridax Takes the wind; Boerhavia Boards animals; Hyacinth Hitches on water.**"'),
        'Weed control methods': _r('"**Cultural, Mechanical, Chemical, Biological**": "**C**ats **M**ake **C**ats **B**ark."'),
    },
    'Crop Diseases': {
        'Viral diseases': _r('"**Viruses need a Vehicle**": streak (leafhopper), mosaic (whitefly), rosette (aphid).'),
        'Fungal diseases': _r('"**Rust, Smut, Blast, Black pod, Damping off**": fungi love damp.'),
    },
    'Crop Pests': {
        'Classification of insect pests by mouthparts': _r('"**Aphids, Capsids, Stainers, Whiteflies: Suck And Spread viruses**"; grasshoppers, beetles, termites and caterpillars bite and chew.'),
        'Pest control methods': _r('"**IPM = I Pick Many**": combine cultural, biological, mechanical and (a little) chemical control.'),
    },
    'Forest Management (Silviculture)': {
        'Forest regeneration and conservation': _r('"**Agri = crops, Silvi = trees, Pastoral = pasture**": join them to name the agroforestry system.'),
        'Timber processing': _r('"**Fell, Log, Season, Saw, Treat.**"'),
    },
    'Forms and Classification of Major Farm Animals in West Africa': {
        'Breeds of cattle': _r('"**N\'Dama and Muturu: No More tsetse trouble**" (humpless, trypanotolerant); "**White Fulani, Red Bororo, Sokoto Gudali**" are humped zebus.'),
        'Breeds of sheep and goats': _r('Sheep: "**You Use Big Wool**": Yankasa, Uda, Balami, West African Dwarf. Goats: Red Sokoto, Sahel, West African Dwarf.'),
        'Pigs': _r('"**Large Landraces Do Hop**": Large White, Landrace, Duroc, Hampshire.'),
    },
    'General Terminologies in Animal Production': {
        'Acts of giving birth (parturition)': _r('"**Cows Calve, Ewes Lamb, Does Kid, Sows Farrow, Rabbits Kindle.**"'),
        'Meat names': _r('"**Beef, Veal, Mutton, Chevon, Pork**": cattle, calf, sheep, goat, pig.'),
        'Management terms': _r('Castrates: "**Bullock, Wether, Barrow, Capon**": bull, ram, boar, cockerel.'),
    },
    'Anatomy and Physiology of Farm Animals': {
        'Digestive system of ruminants': _r('"**Real Rabbits Only Act**": Rumen, Reticulum, Omasum, Abomasum.'),
        'Digestive system of monogastrics': _r('Fowl: "**Crop Stores, Proventriculus Prepares, Gizzard Grinds.**"'),
    },
    'Reproduction in Farm Animals': {
        'Gestation and parturition': _r('"**Sow: 3 months, 3 weeks, 3 days (114)**"; "**cow 9 months, ewe and doe 5 months, rabbit 1 month**".'),
        'Hormones of reproduction': _r('"**FSH Forms the follicle, LH Lets the egg go, Progesterone Protects pregnancy, Oxytocin Opens the way (birth, milk).**"'),
        'Reproduction in poultry': _r('"**Hen 21, Duck and Turkey 28**": incubation days.'),
    },
    'Animal Nutrition': {
        'Classes of feeds': _r('"**Roughage is Rough (fibre); Concentrates are Condensed (energy or protein).**"'),
        'Classes of feed nutrients': _r('"**Cows Prefer Fresh Very Moist Water**": Carbohydrates, Proteins, Fats, Vitamins, Minerals, Water.'),
        'Rations': _r('"**Maintenance Merely keeps alive; Production Pays (meat, milk, eggs, work).**"'),
    },
    'Livestock Management': {
        'Systems of management': _r('"**Extensive = Everywhere; Semi = Some of the time; Intensive = Indoors.**"'),
        'Poultry management': _r('"**Deep litter, Battery cage, Free range**": floor, cage, field.'),
    },
    'Animal Health': {
        'Viral diseases': _r('"**New Pox Gets Feet Raw**": Newcastle, fowl Pox, Gumboro, Foot-and-mouth, Rinderpest.'),
        'Bacterial diseases': _r('"**All Brave Teams Must Battle**": Anthrax, Brucellosis, Tuberculosis, Mastitis, Black quarter.'),
        'Protozoan diseases': _r('"**Tsetse Trypanosomes, Coccidia in Chicks, Ticks give redwater (Babesia).**"'),
    },
    'Fisheries and Wildlife': {
        'Fish pond establishment': _r('"**Lime, Fertilize, Fill, Stock**": the pond\'s order before the fish go in.'),
        'Fish processing and preservation': _r('"**Smoke, Dry, Salt, Freeze, Can.**"'),
    },
    'Bee-keeping (Apiculture)': {
        'The bee colony': _r('"**Queen Lays, Drones Date, Workers Work.**"'),
        'Products of bees': _r('"**Honey, Wax, Propolis, Royal jelly, Venom**": "**H**appy **W**orkers **P**roduce **R**ich **V**alue."'),
    },
    'Factors of Agricultural Production': {
        'The four factors': _r('"**Little Lambs Can March**": Land (rent), Labour (wages), Capital (interest), Management (profit).'),
        'Land tenure systems': _r('"**Communal, Inheritance, Lease, Freehold, Rent, Pledge, Gift, Government**": "**C**ows **I**n **L**agos **F**ind **R**ich **P**astures **G**rowing **G**reen."'),
    },
    'Basic Economic Principles': {
        'Elasticity': _r('"**Quantity over Price, divide by the Old value**": elastic if above 1, inelastic if below 1.'),
        'Demand': _r('"**Price Up, Demand Down**"; the curve shifts right when income, population or a substitute\'s price rises.'),
    },
    'Labour Management': {
        'Types of farm labour': _r('"**Farmers Hire Cousins Cheaply**": Family, Hired, Communal, Contract.'),
    },
    'Farm Management': {
        'Profit calculations': _r('"**Profit = Revenue − Total cost; Gross margin = Revenue − Variable cost.**"'),
        'Assets, liabilities and depreciation': _r('"**Depreciation = (Cost − Scrap) ÷ Years.**"'),
        'Farm records': _r('"**I Prefer Selling Produce Carefully**": Inventory, Production, Sales/purchases, Payroll, Cash.'),
    },
    'Marketing of Agricultural Produce': {
        'Marketing functions': _r('"**Gather, Grade, Pack, Store, Ship, Sell.**"'),
        'Marketing channels': _r('"**Producer → Assembler → Wholesaler → Retailer → Consumer**": "**P**lease **A**sk **W**hen **R**ice **C**omes."'),
    },
    'Agricultural Extension': {
        'Extension teaching methods': _r('"**Individual = one, Group = some, Mass = many.**"'),
        'Adoption of innovations': _r('"**All Interested Educated Teachers Adopt**": Awareness, Interest, Evaluation, Trial, Adoption.'),
    },
    'Farm Surveying and Farmstead Planning': {
        'Survey equipment': _r('"**Chain for distance, Poles for lines, Theodolite for angles, Compass for bearings.**"'),
        'Farmstead planning': _r('"**House High, Pond in the Pit, Pens Downwind.**"'),
    },
    'Simple Farm Tools': {
        'Common tools and their uses': _r('"**Trowel Transplants, Sickle Slices rice, Secateurs Snip, Mattock Muscles out stumps.**"'),
        'Care and maintenance of tools': _r('"**Clean, Oil, Sharpen, Store dry.**"'),
    },
    'Farm Machinery and Implements': {
        'The tractor': _r('"**Drawbar Drags, Hydraulics Hoist, PTO Powers (turns) the implement.**"'),
        'Tillage implements': _r('"**Plough Ploughs Deep; Harrow makes it fine; Ridger Raises ridges.**"'),
    },
    'Mechanization and Sources of Farm Power': {
        'The internal-combustion engine': _r('"**Suck, Squeeze, Bang, Blow**": intake, compression, power, exhaust.'),
        'Sources of farm power': _r('"**Hands, Hooves, Horsepower, Hydro, Heat of the sun, Huffing wind**": human, animal, mechanical, water, solar, wind.'),
    },
    'Processing and Storage': {
        'Storage': _r('"**Silo for Seeds in bulk, Crib for Cobs, Barn for yams.**"'),
        'Preservation methods': _r('"**Dry, Smoke, Salt, Freeze, Can, Pasteurize.**"'),
    },
    'Introduction to Biotechnology': {
        'Areas of agricultural biotechnology': _r('"**Cut, Join, Insert**": cut out a gene, join it into DNA, insert it into the new organism.'),
        'Tissue culture steps': _r('"**Pick, Sterilize, Culture, Root, Harden**": from a small piece to a plantlet in the field.'),
    },
    'Application of ICT in Agriculture': {
        'ICT tools used in agriculture': _r('"**Phones for Prices, GPS for Position, Drones for a Bird\'s-eye view.**"'),
    },
    'Introduction to Agricultural Research and Statistics': {
        'The scientific method': _r('"**Our Plants Have Excellent Results Consistently**": Observation, Problem, Hypothesis, Experiment, Results, Conclusion.'),
        'Agricultural statistics': _r('"**Mean = share it out, Median = Middle, Mode = Most, Range = Rich − Poor.**"'),
    },
}
