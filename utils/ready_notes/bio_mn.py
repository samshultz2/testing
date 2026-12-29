"""Biology: memory lines (mnemonics, catchy phrases, short sentences) put at the
end of the full-notes section they help recall: {part: {section heading: md}}."""


def _r(*lines):
    return '\n'.join('- 🧠 **Remember:** ' + x for x in lines)


MN = {
    'Characteristics of living things': {
        'The characteristics (MR NIGER D, or MRS GREN plus two)': _r(
            '"**Mr Niger D**ances, breathes, eats, feels, grows, excretes and has children, then dies": one sign for each letter.'),
        'Plants and animals compared': _r(
            '"**Plants Stay and Make; Animals Move and Take**": plants are fixed and make food, animals move to find it.'),
        'Viruses: on the border': _r(
            '"**A virus is a pirate: alive only on someone else\'s ship**" (it reproduces only inside a living cell).'),
    },
    'Cell structure & functions': {
        'Organelles and their functions': _r(
            '"**Mitochondria Make power, Ribosomes Read recipes, Golgi Gift-wraps, Lysosomes Liquidate.**"',
            '"**Nucleus = the Boss\'s office; cell membrane = the Gate-man.**"'),
        'Plant cell and animal cell compared': _r(
            '"**Plants have the 3 Cs: Cell wall, Chloroplasts, Central (large) vacuole; animals have Centrioles.**"'),
        'Cell division (in brief)': _r(
            '"**MiTosis makes Two twins; MEiosis makes Eggs (and sperm), four halves.**"',
            'Mitosis stages: "**I Prefer Mangoes And Tea**": Interphase, Prophase, Metaphase, Anaphase, Telophase.'),
    },
    'Levels of organisation (cells, tissues, organs, systems)': {
        'From cell to organism': _r(
            '"**Cute Tiny Organs Stay Organised**": Cell, Tissue, Organ, System, Organism.'),
        'Level 2: colonies': _r('"**Volvox is a Village of cells**": many cells live together but none forms a tissue.'),
        'Surface area to volume ratio': _r(
            '"**Small things have a big skin for their size**": the bigger the organism, the smaller its SA:V ratio, so it needs transport systems.'),
    },
    'Cell reactions & the internal environment': {
        'Diffusion': _r('"**Diffusion goes Downhill**": high to low concentration, no energy.'),
        'Osmosis': _r('"**Osmosis = Only water, across a membrane, towards the salt.**"'),
        'Active transport': _r('"**Active transport pays ATP to go Against the gradient.**"'),
        'The internal environment': _r('"**Homeostasis keeps the Home Steady**": temperature, water, sugar and salts kept constant.'),
    },
    'Classification of living organisms': {
        'The hierarchy of groups (taxa)': _r(
            '"**King Philip Came Over For Good Soup**": Kingdom, Phylum, Class, Order, Family, Genus, Species.'),
        'Binomial nomenclature': _r('"**Genus is the surname, species is the first name**": written *Homo sapiens*, Genus with a capital.'),
        'The five kingdoms': _r('"**My Pet Fish Plays Alone**": Monera, Protista, Fungi, Plantae, Animalia.'),
        'Invertebrates': _r(
            '"**Annelids are Rings, Arthropods have Joints, Molluscs have a Muscular foot.**"',
            'Insect = "**3, 3, 2**": 3 body parts, 3 pairs of legs, 2 antennae (1 pair).'),
        'Vertebrates (chordates)': _r('"**Fish Always Rest Before Moving**": Fish, Amphibians, Reptiles, Birds, Mammals.'),
    },
    'Autotrophic nutrition & photosynthesis': {
        'Photosynthesis': _r(
            '"**Six Carbon dioxides and Six Waters make one Sugar and Six Oxygens.**"',
            '"**CLAW**": Carbon dioxide, Light, A chlorophyll-containing leaf, Water are the needs.'),
        'The leaf: adapted for photosynthesis': _r('"**Palisade cells are Packed with chloroplasts, like Pills in a box, under the top skin.**"'),
        'Photosynthesis and respiration compared': _r('"**Photosynthesis Puts together, respiration Rips apart.**"'),
    },
    'Heterotrophic nutrition': {
        'Types of heterotrophic nutrition': _r(
            '"**HSP**": Holozoic Swallow, Saprophytes Soak up the dead, Parasites Plunder the living.'),
        'Teeth and feeding in mammals': _r(
            '"**I Cut, Canines Tear, Premolars and Molars Grind**".',
            'Human dental formula: "**2-1-2-3**" in each half jaw, 32 teeth in all.'),
    },
    'Mineral requirements & deficiencies': {
        'Vitamins': _r(
            '"**A for eyes, B for beriberi, C for cuts and gums (scurvy), D for bones (rickets), K for clotting.**"',
            'Fat-soluble vitamins: "**ADEK**" (the rest, B and C, dissolve in water).'),
        'Mineral salts in man': _r('"**Iron for blood, Iodine for the neck, Calcium for bones and teeth.**"'),
        'Mineral requirements of plants': _r(
            '"**N for New leaves, P for Pretty roots, K for Keeping healthy, Mg for green.**"'),
        'Carbohydrates': _r('"**Carbs are the Car fuel**": quick energy; fats are the reserve tank; proteins build the body.'),
    },
    'Digestion in mammals': {
        'Enzymes': _r('"**Enzymes end in -ase and work like keys in locks**": one enzyme, one substrate; heat above about 40 °C spoils them.'),
        'The alimentary canal (gut) and what happens in each part': _r(
            '"**My Old Sheep Don\'t Ignore Crunchy Rice**": Mouth, Oesophagus, Stomach, Duodenum, Ileum, Colon, Rectum.',
            '"**Ptyalin in the Pit (mouth), Pepsin in the Pouch (stomach), Trypsin in the Tube (duodenum).**"'),
        'The liver and digestion': _r('"**Liver Lays bile, Gall bladder Guards it, fat gets Broken into drops (emulsified).**"'),
    },
    'Food tests': {
        'Summary table (as a list)': _r(
            '"**Iodine Is Inky for starch; Benedict Blushes Brick-red for sugar; Biuret Blooms violet for protein; Paper goes see-through for fat.**"',
            'Sucrose needs "**Boil in acid first, then Benedict**": a non-reducing sugar.'),
        'Test for vitamin C (ascorbic acid)': _r('"**C Clears the colour**": vitamin C decolourises blue DCPIP.'),
    },
    'Transport in plants and animals': {
        'Blood': _r(
            '"**Red cells Ride oxygen, White cells War on germs, Platelets Plug cuts, Plasma Packs everything else.**"'),
        'The heart': _r(
            '"**Right side = Rubbish (deoxygenated) blood to the lungs; Left side = Lively (oxygenated) blood to the body.**"',
            'Valves: "**Tricuspid on the Right (Try Right), Bicuspid on the Left (Be Left)**".'),
        'Blood vessels': _r('"**Arteries Away, Veins Visit (back), Capillaries Connect.**"'),
        'Transport in flowering plants': _r('"**Xylem = Xtra water going up; Phloem = Food going both ways.**"'),
    },
    'Respiration': {
        'Aerobic respiration': _r('"**Air in, energy out**": glucose + oxygen → carbon(IV) oxide + water + much energy.'),
        'Anaerobic respiration': _r('"**Yeast makes You drunk (ethanol + CO\\(_2\\)); muscles make you sore (lactic acid).**"'),
        'Respiratory quotient (RQ)': _r('"**RQ = CO\\(_2\\) Out ÷ O\\(_2\\) In**": carbohydrate 1.0, protein about 0.9, fat about 0.7 ("**Carbs 1, Proteins 9, Fats 7**").'),
        'Gaseous exchange': _r('"**Fish use Gills, Insects use Tracheae, Toads use Skin and Mouth, Mammals use Lungs.**"'),
    },
    'Excretion': {
        'Excretory structures in different organisms': _r(
            '"**Amoeba Vacuums (contractile vacuole), Flatworms Flame, Earthworms Need nephridia, Insects Malpighian.**"'),
        'The mammalian urinary system': _r(
            '"**Kids Use Big Umbrellas**": Kidney, Ureter, Bladder, Urethra.',
            'Nephron: "**Filter, Take back, Throw out**": ultrafiltration, selective reabsorption, excretion of urine.'),
        'The skin as an excretory organ': _r('"**Sweat Sends out Salt, water and a little urea.**"'),
    },
    'Support and movement': {
        'Support in animals: skeletons': _r(
            '"**Breakfast at 7, Lunch at 12, Dinner at 5**": 7 cervical, 12 thoracic, 5 lumbar vertebrae (+ 5 sacral, 4 coccyx = 33).',
            '"**Atlas holds the head Yes (nodding); Axis turns it No (rotating).**"'),
        'Muscles and movement': _r(
            '"**Ligaments Link bone to bone; Tendons Tie muscle to bone.**"',
            '"**Biceps Bends the arm, Triceps sTraightens it**": antagonistic pair.'),
        'Support in plants': _r('"**Turgor keeps the plant Tall; Lignin keeps the tree Tough.**"'),
    },
    'Reproduction': {
        'Asexual reproduction': _r('"**Bacteria Bisect, Yeast Buds, Rhizopus Spores, Hydra Buds too**": one parent, identical offspring.'),
        'Sexual reproduction in flowering plants': _r(
            '"**Can Can Ants Go?**": Calyx, Corolla, Androecium, Gynoecium (outside to inside).',
            '"**Stamen = STAy MEN (male); Pistil = Petticoat (female).**"'),
        'Reproduction in mammals (man)': _r(
            '"**Fertilise in the Fallopian tube, Implant in the uterus.**"',
            'Sperm path: "**SEVEN UP**": Seminiferous tubules, Epididymis, Vas deferens, Ejaculatory duct, (Nothing), Urethra, Penis.'),
    },
    'Growth': {
        'Germination of seeds': _r(
            '"**Water, Warmth, Wind (oxygen)**": the three Ws of germination; light is not needed.',
            '"**Epi = Up (bean), Hypo = Hidden (maize).**"'),
        'Growth curves and phases': _r('"**Lazy, Lively, Leisurely, Level**": lag, log (rapid), slowing, stationary phases of the S-curve.'),
        'Growth in plants': _r('"**Apical makes you Tall, Cambium makes you Chubby (thick).**"'),
    },
    'Co-ordination and control': {
        'The nervous system': _r(
            '"**Cerebrum Chooses, Cerebellum Balances, Medulla Maintains (breathing, heartbeat).**"',
            'Reflex arc: "**Some Smart Rabbits Make Excuses**": Stimulus/receptor, Sensory neurone, Relay neurone, Motor neurone, Effector.'),
        'The sense organs': _r('"**Rods for Rough light (dim), Cones for Colour.**"'),
        'Hormonal (endocrine) control': _r(
            '"**Insulin puts sugar In (lowers blood sugar); Adrenaline Alarms (fight or flight); Thyroxine Throttles metabolism.**"',
            'Plants: "**Auxin Aims shoots at light**" (phototropism).'),
    },
    'Internal structure of plant and mammal': {
        'Plant tissues (a reminder)': _r('"**Parenchyma Packs, Collenchyma Curves, Sclerenchyma Stiffens.**"'),
        'The root': _r('"**Root: Xylem and phloem take turns (alternate) in a Star.**"'),
        'The stem': _r('"**Dicot stem bundles in a Disc (ring); Monocot stem bundles Mixed (scattered).**"'),
        'Monocots and dicots compared (internal)': _r('"**Monocot = One cotyledon, parallel veins; Dicot = Two cotyledons, net veins.**"'),
    },
    'Structural, functional and behavioural adaptations': {
        'Adaptive colouration': _r(
            '"**Camouflage Conceals, Warning colour Warns, Mimicry Mimics (copies).**"'),
        'Structural adaptations': _r('"**Beak shows the menu, feet show the home.**"'),
        'Behavioural adaptations in social insects': _r(
            '"**Queen Lays, Workers Work, Soldiers Shield, Drones Do the mating.**"'),
    },
    'Factors affecting distribution of organisms': {
        'Abiotic factors': _r('"**Abiotic = A-Bio = Not alive**": light, temperature, water, wind, soil, pH.'),
        'Biotic factors': _r('"**Biotic = living Bosses**": predators, parasites, competitors, man.'),
        'Measuring and sampling organisms (ecological instruments and methods)': _r(
            '"**Hygrometer = Humidity, Anemometer = Air speed, Secchi = See into water, Photometer = Photons.**"',
            '"**Quadrat = Quarter-square frame for plants; Pitfall trap = Pit for crawlers.**"'),
    },
    'Symbiotic interactions of plants and animals': {
        'Feeding relationships and energy flow': _r(
            '"**Only a Tenth goes to the next**": about 10% of energy passes up each trophic level.',
            '"**Producers Prepare, Consumers Consume, Decomposers Dismantle.**"'),
        'Nutrient cycling in nature': _r(
            'Nitrogen cycle: "**Fix, Nitrify, Denitrify**": Rhizobium Fixes N\\(_2\\); Nitrosomonas then Nitrobacter Nitrify; Pseudomonas Denitrifies.'),
        'Symbiotic and other interactions (reminder)': _r(
            '"**Mutual = Me and you both win; Commensal = Company, no harm; Parasite = Pain to the host.**"'),
    },
    'Natural habitats': {
        'Aquatic habitats': _r(
            '"**Marine = salt, Fresh = plain, Estuary = both, mixed in the middle.**"',
            'Shore from the top: "**Splash, High, Middle, Low**".'),
        'Terrestrial habitats': _r('"**Forest = tall and wet, Savanna = grass and dry season, Desert = dry and extreme.**"'),
    },
    'Local (Nigerian) biomes': {
        'Comparing the biomes (south to north)': _r(
            '"**Many Rich Gardeners Sell Sweet Dates**": Mangrove, Rainforest, Guinea, Sudan, Sahel, Desert.',
            '"**Going north: less rain, shorter grass, fewer trees.**"'),
        'Tropical rainforest': _r('"**Rainforest has floors like a storey building**": emergents, canopy, understorey, shrubs, ground layer.'),
        'Sahel savanna and desert': _r('"**Xerophytes are eXtra-dry plants**": deep roots, thick cuticle, spines for leaves.'),
    },
    'The ecology of populations': {
        'Population characteristics': _r('"**Density = Dwellers ÷ Area.**"'),
        'Factors affecting population size': _r(
            '"**BIDE**": Births and Immigration add; Deaths and Emigration subtract.'),
        'Ecological succession': _r('"**Pioneers Prepare, Climax Crowns**": pioneer → intermediate → climax community.'),
        'Adaptation for survival: competition': _r('"**Intra = Inside one species; Inter = Into another species.**"'),
    },
    'Soil': {
        'Soil components': _r('"**MOWAL**": Mineral matter, Organic matter (humus), Water, Air, Living organisms.'),
        'Soil particles and types': _r(
            '"**Sand Sinks water fast, Clay Clings to it, Loam is Lovely for crops.**"',
            'Size order: "**Great Sand Sits, Clay Comes last**": gravel > sand > silt > clay.'),
        'Soil erosion and conservation': _r('"**Cover it, Contour it, Crop-rotate it**": three ways to keep soil.'),
    },
    'Humans and environment': {
        'Diseases': _r(
            'Viruses: "**My Poor Child Has Yellow Spots**": Measles, Polio, Chickenpox, HIV, Yellow fever, Smallpox.',
            'Bacteria: "**Tired Cows Take Grass**": Typhoid, Cholera, Tuberculosis, Gonorrhoea (and tetanus).',
            'Malaria: "**Plasmodium Parasite, Anopheles Airline**" (the female mosquito carries it).'),
        'Pollution': _r('"**CO Chokes blood, SO\\(_2\\) Sours rain, CO\\(_2\\) Cooks the globe.**"'),
        'Conservation of natural resources': _r('"**Reduce, Reuse, Recycle, Replant.**"'),
    },
    'Variation in population': {
        'Types of variation': _r(
            '"**Continuous = a Continuum (height, weight); Discontinuous = Distinct groups (blood group, tongue rolling).**"'),
        'Fingerprints': _r('"**ALW**": Arch, Loop, Whorl: "**A Lovely Whirl**".'),
        'Applications of discontinuous variation': _r('"**O Offers to all (donor); AB Accepts all (recipient).**"'),
    },
    'Heredity': {
        'Basic terms': _r(
            '"**Genotype = Genes (the code); Phenotype = Physical (what you see).**"',
            '"**Homozygous = Same pair (AA, aa); Heterozygous = Hybrid pair (Aa).**"'),
        'Monohybrid crosses and genetic ratios': _r('"**3 to 1 for two hybrids (Aa × Aa), 1 to 1 for the test cross (Aa × aa).**"'),
        'Sickle-cell anaemia (genotypes)': _r('"**AS + AS = one in four SS**": carriers should test before marriage.'),
        'Sex determination': _r('"**Mum always gives X; Dad Decides (X or Y).**"'),
        'Sex-linked characters': _r('"**Haemophilia and Colour blindness Hide on X, so boys show them.**"'),
    },
    'Biotechnology': {
        'Genetic engineering (recombinant DNA technology)': _r(
            '"**Cut, Paste, Copy**": cut the gene out (restriction enzyme), paste it into a plasmid (ligase), let bacteria copy it.'),
        'Applications of biotechnology': _r('"**Yeast for Yum (bread, wine), Bacteria for Bottles of medicine (antibiotics, insulin).**"'),
        'Cloning and tissue culture': _r('"**Clone = Carbon copy**": asexual, genetically identical.'),
    },
    'Theories of evolution': {
        "Lamarck's theory (Lamarckism)": _r('"**Lamarck = Lifetime Learning passed on**": use and disuse, inheritance of acquired characters (rejected).'),
        "Darwin's theory (Darwinism): natural selection": _r(
            '"**VOSS**": Variation, Over-production, Struggle for existence, Survival of the fittest.'),
        'Theories on the origin of life': _r('"**Special creation, Spontaneous generation, Steady state, Organic (chemical) evolution.**"'),
    },
    'Evidence of evolution': {
        '2. Comparative anatomy': _r(
            '"**Homologous = Home is the same (same bones), jobs differ; Analogous = Acts the same, built differently.**"',
            '"**Vestigial = Vanishing**": appendix, coccyx, wisdom teeth.'),
        '1. Fossil records (palaeontology)': _r('"**Deeper rock, older life.**"'),
        'Lines of evidence': _r('"**Fossils Can Easily Make Good Clues**": Fossils, Comparative anatomy, Embryology, Molecular, Geographical distribution, Classification.'),
    },
}
