r"""Economics formula and fact sheet: every JAMB syllabus topic (the headings
match the coded topics in utils/ready_notes/economics.py PLAN). Each formula
says what its letters stand for; "⚡ Shortcut:" gives the fastest exam route
where one exists. Maths only in \( \) and \[ \]; money in ₦.
"""

BODY = r"""
## Economics as a Science
- **Basic problem:** scarcity (unlimited wants, limited resources) → choice → scale of preference → opportunity cost
- **Opportunity cost:** the next best alternative given up ⚡ Shortcut: it is ONE alternative (the best one forgone), never the money spent
- **Positive vs normative:** positive statements can be tested ("what is"); normative statements are opinions ("what ought to be", "should")
- **Production possibility curve:** points on it are efficient, inside = unemployment/waste, outside = unattainable · concave shape = increasing opportunity cost ⚡ Shortcut: an outward shift means economic growth

## Economic Systems
- **Types:** capitalist / free market (private ownership, price mechanism) · socialist / command (state ownership, central planning) · mixed (both; Nigeria)
- **Price mechanism answers:** what to produce, how to produce, for whom to produce
- **Features of capitalism:** profit motive, consumer sovereignty, competition · **socialism:** equal distribution, no private profit ⚡ Shortcut: "consumer sovereignty" and "price mechanism" → capitalism; "central planning" → socialism

## Methods and Tools of Economic Analysis
- **Mean:** \( \bar x = \dfrac{\sum fx}{\sum f} \) · **median** = middle value in order (position \( \tfrac{n + 1}{2} \)) · **mode** = most frequent ⚡ Shortcut: data with extreme values → the median is the better average
- **Percentage change:** \( \dfrac{\text{new} - \text{old}}{\text{old}} \times 100 \)
- **Index number:** \( \dfrac{\text{value in current year}}{\text{value in base year}} \times 100 \) ⚡ Where: base year index = 100
- **Range and standard deviation:** range = highest − lowest · \( \sigma = \sqrt{\dfrac{\sum f(x - \bar x)^2}{\sum f}} \)
- **Pie chart angle:** \( \dfrac{\text{item}}{\text{total}} \times 360^\circ \)
- **Methods:** deductive (general → particular) and inductive (particular → general) reasoning

## The Theory of Demand
- **Law of demand:** price rises → quantity demanded falls (other things equal) · demand curve slopes down
- **Movement vs shift:** a change in the good's own price moves along the curve; income, tastes, prices of related goods, population shift it ⚡ Shortcut: "change in quantity demanded" = movement; "change in demand" = shift
- **Price elasticity of demand:** \( PED = \dfrac{\%\Delta Q_d}{\%\Delta P} = \dfrac{\Delta Q}{\Delta P} \times \dfrac{P}{Q} \) ⚡ Where: \(P, Q\) = original price and quantity ⚡ Shortcut: \( |PED| > 1 \) elastic, \( < 1 \) inelastic, \( = 1 \) unitary, 0 perfectly inelastic (vertical curve), ∞ perfectly elastic (horizontal)
- **Elasticity and revenue:** elastic → a price cut raises total revenue · inelastic → a price rise raises total revenue ⚡ Shortcut: if price and total revenue move the same way, demand is inelastic
- **Income elasticity:** \( YED = \dfrac{\%\Delta Q_d}{\%\Delta Y} \): positive normal good, negative inferior good, above 1 luxury
- **Cross elasticity:** \( XED = \dfrac{\%\Delta Q_A}{\%\Delta P_B} \): positive substitutes, negative complements, 0 unrelated
- **Exceptions (abnormal demand):** Giffen goods, goods of ostentation (Veblen), expected future price rises

## The Theory of Consumer Behaviour
- **Marginal utility:** \( MU = \dfrac{\Delta TU}{\Delta Q} \) ⚡ Where: \(TU\) = total utility ⚡ Shortcut: \(TU\) is greatest where \( MU = 0 \)
- **Law of diminishing marginal utility:** each extra unit gives less satisfaction
- **Consumer equilibrium:** \( \dfrac{MU_A}{P_A} = \dfrac{MU_B}{P_B} = \dots \) ⚡ Shortcut: spend the next naira where it gives the most utility per naira
- **Consumer surplus:** what the consumer is willing to pay − what they actually pay (area under the demand curve above the price)
- **Indifference curves:** slope = marginal rate of substitution; equilibrium where the budget line touches the highest curve · **paradox of value:** water (high total utility, low MU) is cheaper than diamonds

## The Theory of Supply
- **Law of supply:** price rises → quantity supplied rises · supply curve slopes up
- **Shifts:** cost of production, technology, weather, taxes/subsidies, prices of related goods ⚡ Shortcut: a tax shifts supply left (up); a subsidy shifts it right (down)
- **Price elasticity of supply:** \( PES = \dfrac{\%\Delta Q_s}{\%\Delta P} \) ⚡ Shortcut: a straight supply line through the origin has \( PES = 1 \); through the price axis → elastic; through the quantity axis → inelastic
- **Joint (jointly) supplied goods:** beef and hide · **competitive supply:** one land used for maize or cassava

## The Theory of Price Determination
- **Equilibrium:** quantity demanded = quantity supplied ⚡ Shortcut: with \( Q_d = a - bP \) and \( Q_s = c + dP \): \( P^* = \dfrac{a - c}{b + d} \)
- **Shifts:** demand up → price and quantity up · supply up → price down, quantity up
- **Price control:** maximum price below equilibrium → shortage, queues, black market · minimum price above equilibrium → surplus (e.g. minimum wage → unemployment)
- **Tax incidence:** inelastic demand → consumers bear most of the tax · elastic demand → producers bear most ⚡ Shortcut: the less elastic side bears more of the tax
- **Tax revenue:** tax per unit × quantity sold after the tax

## The Theory of Production
- **Products:** \( TP = \) total output · \( AP = \dfrac{TP}{L} \) · \( MP = \dfrac{\Delta TP}{\Delta L} \) ⚡ Where: \(L\) = units of the variable factor (labour) ⚡ Shortcut: \(MP\) cuts \(AP\) at the top of \(AP\); \(TP\) is greatest where \( MP = 0 \)
- **Law of variable proportions (diminishing returns):** adding more of one factor to fixed factors eventually makes MP fall
- **Stages of production:** I (AP rising) · II (AP falling, MP positive: rational stage) · III (MP negative)
- **Returns to scale:** increasing, constant, decreasing (all factors changed together)
- **Division of labour** is limited by the size of the market

## Theory of Costs and Revenue
- **Costs:** \( TC = TFC + TVC \) · \( AC = \dfrac{TC}{Q} = AFC + AVC \) · \( MC = \dfrac{\Delta TC}{\Delta Q} \) · \( AFC = \dfrac{TFC}{Q} \) ⚡ Shortcut: AFC always falls as output rises; MC cuts AC and AVC at their lowest points
- **Revenue:** \( TR = P \times Q \) · \( AR = \dfrac{TR}{Q} = P \) · \( MR = \dfrac{\Delta TR}{\Delta Q} \)
- **Profit:** \( \pi = TR - TC \) · greatest profit where \( MC = MR \) (and MC rising) ⚡ Shortcut: normal profit is included in costs; "supernormal profit" = \( TR > TC \)
- **Break-even and shut-down:** break-even where \( TR = TC \) (\( AR = AC \)) · short-run shut-down if price < AVC · long-run exit if price < AC
- **Break-even output:** \( Q = \dfrac{TFC}{P - AVC} \) ⚡ Where: \( P - AVC \) = contribution per unit
- **Short vs long run:** in the long run all costs are variable

## Market Structures
- **Perfect competition:** many firms, identical product, free entry, price takers · \( P = AR = MR \) · long run: normal profit only, \( P = MC = \min AC \)
- **Monopoly:** one seller, barriers to entry, price maker · \( AR \) slopes down, \( MR \) below it · can earn supernormal profit in the long run · price discrimination needs separate markets and different elasticities ⚡ Shortcut: for a straight-line demand, MR falls twice as steeply as AR
- **Monopolistic competition:** many firms, differentiated products (branding) · **oligopoly:** few firms, interdependent, kinked demand curve, price rigidity
- **Concentration:** cartels (OPEC), mergers · natural monopoly (electricity, water)

## National Income
- **GDP:** value of final goods and services produced within the country · **GNP** \( = GDP + \) net income from abroad · **NNP** \( = GNP - \) depreciation ⚡ Shortcut: national income (at factor cost) \( = NNP - \) indirect taxes \( + \) subsidies
- **Expenditure method:** \( Y = C + I + G + (X - M) \) ⚡ Where: \(C\) = consumption, \(I\) = investment, \(G\) = government spending, \(X - M\) = net exports
- **Per capita income:** \( \dfrac{\text{national income}}{\text{population}} \) · **real income** \( = \dfrac{\text{money income}}{\text{price index}} \times 100 \)
- **Consumption and saving:** \( APC = \dfrac CY \) · \( MPC = \dfrac{\Delta C}{\Delta Y} \) · \( MPC + MPS = 1 \) · \( APC + APS = 1 \)
- **Multiplier:** \( k = \dfrac{1}{1 - MPC} = \dfrac{1}{MPS} \) · change in income \( = k \times \) change in injection ⚡ Shortcut: MPC 0.8 → multiplier 5; open economy \( k = \dfrac{1}{MPS + MPT + MPM} \)
- **Methods:** output (value added), income, expenditure · double counting is avoided by using final goods or value added

## Money and Inflation
- **Quantity theory (Fisher):** \( MV = PT \) ⚡ Where: \(M\) = money supply, \(V\) = velocity of circulation, \(P\) = price level, \(T\) = transactions ⚡ Shortcut: with \(V\) and \(T\) fixed, doubling \(M\) doubles \(P\)
- **Value of money:** \( \propto \dfrac{1}{\text{price level}} \) · **inflation rate** \( = \dfrac{CPI_{\text{now}} - CPI_{\text{before}}}{CPI_{\text{before}}} \times 100 \)
- **Functions of money:** medium of exchange, measure of value, store of value, standard of deferred payment · **qualities:** acceptability, durability, portability, divisibility, homogeneity, scarcity
- **Demand for money (Keynes):** transactions, precautionary, speculative motives
- **Types of inflation:** demand-pull (too much money chasing too few goods), cost-push, imported, hyperinflation · **deflation** is a general fall in prices ⚡ Shortcut: inflation helps debtors, hurts creditors and fixed-income earners
- **Credit creation:** money multiplier \( = \dfrac{1}{\text{cash reserve ratio}} \) · total deposits \( = \dfrac{\text{initial deposit}}{r} \) ⚡ Shortcut: 10% reserve ratio → ₦1 000 deposit can become ₦10 000 in deposits

## Financial Institutions
- **Central Bank of Nigeria:** issues currency, banker to government and banks, lender of last resort, controls money supply
- **Monetary policy tools:** open market operations, bank rate (Monetary Policy Rate), cash reserve ratio, liquidity ratio, special deposits, moral suasion ⚡ Shortcut: to fight inflation, the CBN sells securities and raises rates and reserve ratios (tight money)
- **Commercial banks:** accept deposits, give loans, create credit · **merchant/development banks:** long-term finance (Bank of Industry, Bank of Agriculture)
- **Money market** (short-term: treasury bills, call money) · **capital market** (long-term: shares, bonds; Nigerian Exchange) · **SEC** regulates the capital market · NDIC insures deposits

## Public Finance
- **Taxes:** direct (income, company, capital gains tax) and indirect (VAT, excise, import duties)
- **Tax systems:** progressive (rate rises with income) · proportional (same rate) · regressive (poor pay a larger share of income) ⚡ Shortcut: indirect taxes like VAT are regressive in effect
- **Canons of taxation (Adam Smith):** equity, certainty, convenience, economy
- **Budget:** surplus (revenue > spending) · deficit (spending > revenue) · balanced ⚡ Shortcut: deficit budget → expansionary (fights recession); surplus budget → contractionary (fights inflation)
- **Revenue allocation** in Nigeria: federal, state, local governments · principles: derivation, population, need, even development
- **Public debt:** internal and external

## Economic Growth and Development
- **Growth rate of real GDP:** \( \dfrac{GDP_{\text{now}} - GDP_{\text{before}}}{GDP_{\text{before}}} \times 100 \)
- **Growth vs development:** growth = rise in output; development = growth plus better living standards (health, education, less poverty) ⚡ Shortcut: Human Development Index uses life expectancy, education and income
- **Obstacles in developing countries:** low capital, poor infrastructure, rapid population growth, corruption, over-dependence on one export, brain drain
- **Development plans** in Nigeria: national development plans, rolling plans, Vision 2020, NEEDS

## Agriculture in Nigeria
- **Importance:** food, raw materials, employment, foreign exchange, market for industrial goods
- **Problems:** subsistence farming, poor storage, land tenure, poor finance, pests, lack of modern tools
- **Government schemes:** Operation Feed the Nation (1976), Green Revolution (1980), River Basin Development Authorities, Anchor Borrowers' Programme ⚡ Shortcut: match the year: OFN 1976 (Obasanjo), Green Revolution 1980 (Shagari)
- **Agricultural prices are unstable** because supply depends on weather and demand is inelastic (cobweb theory) · commodity boards and buffer stocks try to stabilise them

## Industry and Industrialization
- **Location factors:** raw materials, market, power, labour, transport, water, government policy
- **Localisation:** concentration of an industry in one area (external economies) · **strategies:** import substitution, export promotion
- **Indigenisation:** Nigerian Enterprises Promotion Decrees (1972, 1977) · **privatisation / commercialisation** (1988 onward)
- **Economies of scale:** internal (technical, managerial, financial, marketing, risk-bearing) · external (from the industry's growth in an area) ⚡ Shortcut: AC falls with economies of scale, rises with diseconomies

## Natural Resources and the Nigerian Economy
- **Oil:** main source of government revenue and foreign exchange since the 1970s (discovered at Oloibiri, 1956) · NNPC, OPEC member since 1971
- **Effects of oil dependence:** neglect of agriculture ("Dutch disease"), price shocks, environmental damage in the Niger Delta ⚡ Shortcut: Oloibiri 1956, OPEC 1971
- **Other resources:** coal (Enugu), tin (Jos), limestone (cement), gold, bitumen, natural gas
- **Conservation:** prevent wasteful exploitation for future generations

## Business Organizations
- **Types:** sole proprietorship (unlimited liability) · partnership (2–20, unlimited liability except limited partners) · limited companies (private: up to 50 members, shares not offered to the public · public: shares sold to the public on the stock exchange) · co-operatives · public corporations
- **Sources of finance:** shares (equity), debentures, loans, retained profit, trade credit ⚡ Shortcut: shareholders own the company and get dividends; debenture holders are creditors and get fixed interest
- **Limited liability:** owners lose only what they invested · **public enterprises** aim at welfare, not profit
- **Growth:** horizontal integration (same stage), vertical (different stages), conglomerate (unrelated)

## Population
- **Growth rate:** \( (\text{birth rate} - \text{death rate}) + \text{net migration} \) ⚡ Where: rates are usually per 1 000 people ⚡ Shortcut: birth rate 40, death rate 15 per 1 000 → natural increase 25 per 1 000 = 2.5%
- **Density:** \( \dfrac{\text{population}}{\text{land area}} \) · **dependency ratio:** \( \dfrac{\text{people under 15} + \text{over 64}}{\text{people aged 15–64}} \times 100 \)
- **Malthus:** population grows geometrically, food arithmetically → checks (famine, disease, war)
- **Optimum population:** gives the highest income per head · under- and over-population compared with resources
- **Labour force:** people of working age who are working or looking for work · **unemployment rate** \( = \dfrac{\text{unemployed}}{\text{labour force}} \times 100 \) · types: frictional, structural, cyclical, seasonal, disguised

## International Trade
- **Comparative advantage:** a country should produce what it has the lower opportunity cost in ⚡ Shortcut: work out each country's opportunity cost of each good; the lower one specialises
- **Terms of trade:** \( \dfrac{\text{index of export prices}}{\text{index of import prices}} \times 100 \) ⚡ Shortcut: above 100 is "favourable" (exports buy more imports)
- **Balance of payments:** current account (visible trade + invisibles + transfers) · capital account · official financing ⚡ Shortcut: balance of trade = visible exports − visible imports only
- **Correcting a deficit:** devaluation (works if the Marshall–Lerner condition holds: sum of export and import elasticities > 1), tariffs, quotas, exchange control
- **Exchange rates:** fixed, floating, managed float · devaluation makes exports cheaper and imports dearer

## International Economic Organizations
- **IMF** (1944, Bretton Woods): short-term balance of payments help, exchange stability · **World Bank (IBRD):** long-term development loans
- **WTO** (1995, replaced GATT): free trade rules · **OPEC** (1960): oil producers · **ECOWAS** (1975, Lagos): West African integration · **AfDB** (1964): African development
- **African Union** (2002, replaced OAU 1963) · **UNCTAD:** trade and development for poorer countries ⚡ Shortcut: IMF = short-term (balance of payments); World Bank = long-term (projects)

## Factors of Production and their Theories
- **Factors and rewards:** land → rent · labour → wages · capital → interest · entrepreneur → profit ⚡ Shortcut: "LLCE → RWIP"
- **Land:** fixed in supply, reward is economic rent · **economic rent** = earnings above transfer earnings (what keeps the factor in its present use)
- **Capital:** man-made goods used for production · capital formation needs saving · depreciation = capital consumption
- **Labour:** efficiency depends on education, health, tools, wages · mobility (occupational, geographical)
- **Entrepreneur:** bears uninsurable risks, organises the other factors
- **Wage theories:** marginal productivity theory (wage = value of marginal product), subsistence theory, bargaining theory · trade unions raise wages through collective bargaining
"""
