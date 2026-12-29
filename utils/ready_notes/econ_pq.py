"""Economics: real past questions from the question bank, worked step by step
(PQ, put into each topic's notes) and the same kind of questions answered in
seconds (FAST, added to the Shortcuts tab). NEW holds shortcuts for topics
that had none. Calculations follow Formula / Given / Solution / Answer, one
step per line."""

PQ = {}
FAST = {}
NEW = {}

PQ['Economics as a Science'] = r"""
- JAMB 2025: Economic problems arise mainly as a result of ...
  - **Method:** the basic economic problem is **scarcity**: unlimited wants, limited resources.
  - **Answer:** **limitations in the availability of resources**.
- JAMB 2026: A shift in the production possibility frontier could result from ...
  - **Method:** a point moving along the PPF is a change in the combination of goods; the whole curve shifts only when the economy's capacity changes (resources or technology).
  - **Answer:** **changes in production techniques**.
  - **Watch out:** unemployment puts the economy **inside** the curve; it does not shift it.
- JAMB 2023: Which of these is an example of a free good?
  - **Method:** a free good has no scarcity and no price: nobody had to give anything up for it.
  - **Answer:** **water in the ocean**.
  - **Watch out:** "free education" and a dinner you did not pay for are economic goods: someone paid for them.
- JAMB 2022: A scale of preference shows ...
  - **Answer:** a **consumer's wants in order of priority**.
"""

FAST['Economics as a Science'] = r"""
- ⚡ JAMB 2025: cause of economic problems → **limited resources** (scarcity).
- ⚡ JAMB 2024: not shown on a PPC → **economic development** (it shows scarcity, choice, opportunity cost and unemployment).
- ⚡ JAMB 2023: free good → **water in the ocean**.
"""

PQ['Economic Systems'] = r"""
- JAMB 2026: An economic system in which the producer and the consumer are the same is a ...
  - **Clue:** people produce only for their own use.
  - **Answer:** **subsistence economy**.
- JAMB 2024: Producers in a free market economy are more efficient as a result of ...
  - **Answer:** **the existence of competition** (the profit motive forces firms to cut waste).
- JAMB 2022: A major disadvantage of a capitalist economy is that it ...
  - **Answer:** **worsens income inequality** among citizens.
- JAMB 2020: Collectivism refers to the management of state enterprises in a ...
  - **Answer:** **socialist economy**.
- JAMB 2025: In a free market economy, resources are allocated through the ...
  - **Answer:** **price mechanism** (not a planning committee).
"""

FAST['Economic Systems'] = r"""
- ⚡ JAMB 2026: producer = consumer → **subsistence economy**.
- ⚡ JAMB 2025: advantage of capitalism → **efficient allocation of resources**.
- ⚡ JAMB 2020: collectivism → **socialist economy**.
"""

NEW['Economic Systems'] = r"""
## ⚡ Spot the system from one clue
- **Price mechanism, private ownership, profit motive, consumer sovereignty** → **capitalism (free market)**.
- **State ownership, central planning, collectivism** → **socialism / command economy**.
- **Both private and public sectors** → **mixed economy** (Nigeria).
- **Produce only for own use** → **subsistence economy**.
- Capitalism's weakness → **income inequality**; socialism's weakness → **lack of incentive** and bureaucracy.
"""

PQ['Methods and Tools of Economic Analysis'] = r"""
- JAMB 2025: Daily wages (USD) 20, 30, 40, 50 are earned by 1, 4, 3 and 2 workers. Find the mean wage.
  - **Formula:** \( \bar{x} = \dfrac{\sum fx}{\sum f} \)
  - **Given:** x = 20, 30, 40, 50; f = 1, 4, 3, 2
  - **Step 1:** \( \sum fx = 20 + 120 + 120 + 100 = 360 \)
  - **Step 2:** \( \sum f = 1 + 4 + 3 + 2 = 10 \)
  - **Step 3:** \( \bar{x} = \dfrac{360}{10} = 36 \)
  - **Answer:** **USD 36**
- JAMB 2024: Find the median of 14, 13, 29, 15, 13, 17, 12.
  - **Step 1:** arrange in order: 12, 13, 13, 14, 15, 17, 29
  - **Step 2:** 7 numbers, so the median is the \( \tfrac{7 + 1}{2} = 4 \)th number
  - **Answer:** **14**
- JAMB 2022: In a pie chart a city's population is shown by 45°. The country has 10 million people. Find the city's population.
  - **Formula:** \( \text{value} = \dfrac{\text{angle}}{360^\circ} \times \text{total} \)
  - **Step 1:** \( \dfrac{45}{360} = \dfrac{1}{8} \)
  - **Step 2:** \( \dfrac{1}{8} \times 10\,000\,000 = 1\,250\,000 \)
  - **Answer:** **1.25 million**
- JAMB 2023: A generalisation based on observed facts is ...
  - **Answer:** **inductive reasoning** (facts → general rule); deductive goes from a general rule to particular cases.
"""

FAST['Methods and Tools of Economic Analysis'] = r"""
- ⚡ JAMB 2024: median of 14, 13, 29, 15, 13, 17, 12 → order them → middle (4th) → **14**.
- ⚡ JAMB 2022: 45° of 10 million → 45/360 = 1/8 → **1.25 million**.
- ⚡ JAMB 2026: the range → **spread** of a set of data (highest − lowest).
"""

PQ['The Theory of Demand'] = r"""
- JAMB 2026: At a price of N25 the quantity demanded is 80; when the price falls to N20 the quantity demanded is 100. Find the price elasticity of demand.
  - **Formula:** \( PED = \dfrac{\%\Delta Q}{\%\Delta P} \)
  - **Given:** \( P_1 = 25,\ P_2 = 20,\ Q_1 = 80,\ Q_2 = 100 \)
  - **Step 1:** \( \%\Delta Q = \dfrac{100 - 80}{80} \times 100 = 25\% \)
  - **Step 2:** \( \%\Delta P = \dfrac{20 - 25}{25} \times 100 = -20\% \)
  - **Step 3:** \( PED = \dfrac{25}{20} = 1.25 \) (ignore the minus sign)
  - **Answer:** **1.25** (elastic, because it is greater than 1)
- JAMB 2023: Given \( Q_d = 30 - 4P \), with P = 4 and Q = 14, find the price elasticity of demand.
  - **Formula:** \( PED = \dfrac{\Delta Q}{\Delta P} \times \dfrac{P}{Q} \)
  - **Step 1:** from \( Q_d = 30 - 4P \), \( \dfrac{\Delta Q}{\Delta P} = -4 \)
  - **Step 2:** \( PED = 4 \times \dfrac{4}{14} = \dfrac{16}{14} \)
  - **Step 3:** \( \dfrac{16}{14} = 1.14 \)
  - **Answer:** **1.14**
- JAMB 2025: Which will shift the demand curve for cocoa to the right?
  - **Method:** a change in the commodity's **own price** moves along the curve; a change in income, tastes or other prices **shifts** it.
  - **Answer:** **an increase in consumers' income**.
- JAMB 2022: A rise in demand for one commodity lowers demand for another if both are in ...
  - **Answer:** **competitive demand** (substitutes).
"""

FAST['The Theory of Demand'] = r"""
- ⚡ JAMB 2026: P 25 → 20, Q 80 → 100 → 25% ÷ 20% → **1.25**.
- ⚡ JAMB 2023: \( Q = 30 - 4P \) at P = 4, Q = 14 → \( 4 \times \tfrac{4}{14} \) → **1.14**.
- ⚡ JAMB 2025: shifts demand right → **rise in income** (own price only moves along the curve).
"""

PQ['The Theory of Consumer Behaviour'] = r"""
- JAMB 2024: If the marginal utility of a commodity is equal to its price, then ...
  - **Rule:** a consumer of one good is in equilibrium where \( MU = P \).
  - **Answer:** **the consumer is in equilibrium**.
- JAMB 2025: When total utility is falling, marginal utility is ...
  - **Rule:** TU rises while MU is positive, is at its maximum when MU = 0, and falls when MU is negative.
  - **Answer:** **negative**.
- JAMB 2026: A commodity is inferior when the ...
  - **Answer:** **income effect is negative** (more income, less bought).
- JAMB 2023: An increase in money income with constant prices results in ...
  - **Answer:** an **outward (parallel) shift of the budget line**.
"""

FAST['The Theory of Consumer Behaviour'] = r"""
- ⚡ JAMB 2024: MU = price → **consumer equilibrium**.
- ⚡ JAMB 2025: TU falling → MU **negative**.
- ⚡ JAMB 2021: price falls but quantity bought does not rise → **inferior** good.
"""

PQ['The Theory of Supply'] = r"""
- WAEC 2020: A seller raised the quantity offered from 200 to 250 units when the price rose by 12.5%. Find the price elasticity of supply.
  - **Formula:** \( PES = \dfrac{\%\Delta Q_s}{\%\Delta P} \)
  - **Step 1:** \( \%\Delta Q_s = \dfrac{250 - 200}{200} \times 100 = 25\% \)
  - **Step 2:** \( PES = \dfrac{25}{12.5} = 2 \)
  - **Answer:** **2.00**
- JAMB 2016: The price of yams falls from N15.00 to N13.50 and quantity supplied falls by 20%. Find the elasticity of supply.
  - **Step 1:** \( \%\Delta P = \dfrac{13.50 - 15.00}{15.00} \times 100 = -10\% \)
  - **Step 2:** \( PES = \dfrac{20}{10} = 2 \)
  - **Answer:** **2.00**
- WAEC 2024: The coefficient of price elasticity of supply is 0.8, so supply is ...
  - **Rule:** less than 1 → inelastic; between 0 and 1 → fairly inelastic.
  - **Answer:** **fairly inelastic**.
- JAMB 2022: In perfectly elastic supply, the supply curve ...
  - **Answer:** **is horizontal** (perfectly inelastic is vertical).
"""

FAST['The Theory of Supply'] = r"""
- ⚡ WAEC 2020: Q 200 → 250 (25%) for a 12.5% price rise → **2.00**.
- ⚡ WAEC 2024: PES = 0.8 → **fairly inelastic**.
- ⚡ JAMB 2023: law of supply: price up → **quantity supplied** up (not "supply").
"""

PQ['The Theory of Price Determination'] = r"""
- JAMB 2026: If \( P = \tfrac12(Q_s + 15) \), what is the quantity supplied at N9.00?
  - **Step 1:** put P = 9: \( 9 = \tfrac12(Q_s + 15) \)
  - **Step 2:** multiply both sides by 2: \( 18 = Q_s + 15 \)
  - **Step 3:** \( Q_s = 18 - 15 = 3 \)
  - **Answer:** **3.0**
- JAMB 2024: A price floor is usually fixed ...
  - **Rule:** a minimum (floor) price is set **above** equilibrium and causes a **surplus**; a maximum (ceiling) price is set **below** equilibrium and causes a **shortage**.
  - **Answer:** **above the equilibrium, and causes surpluses**.
- JAMB 2025: In a free market economy, resources are allocated through the ...
  - **Answer:** **price mechanism**.
- JAMB 2021: The main function of the price mechanism is that it ...
  - **Answer:** **allocates scarce resources**.
"""

FAST['The Theory of Price Determination'] = r"""
- ⚡ JAMB 2026: \( 9 = \tfrac12(Q + 15) \) → 18 − 15 → **3**.
- ⚡ JAMB 2024: price floor → **above** equilibrium → **surplus**.
- ⚡ Price ceiling → **below** equilibrium → **shortage** and black markets.
"""

PQ['The Theory of Production'] = r"""
- JAMB 2023: 40 men on a farm produced an average of 30 tonnes of cassava each. Find the total product.
  - **Formula:** \( TP = AP \times L \)
  - **Given:** AP = 30 tonnes, L = 40
  - **Solution:** \( TP = 30 \times 40 = 1\,200 \)
  - **Answer:** **1 200 tonnes**
- JAMB 2026: If a firm's cost of production keeps rising as output rises, the firm is experiencing ...
  - **Answer:** **diseconomies of scale**.
- JAMB 2024: A firm's average cost falls in the long run because of ...
  - **Answer:** **increasing returns to scale** (economies of scale).
- JAMB 2022: Which is not a cause of diminishing returns?
  - **Method:** diminishing returns happen when more of a variable input is added to a fixed input with **constant** technology.
  - **Answer:** **technological innovations** (they push returns up).
"""

FAST['The Theory of Production'] = r"""
- ⚡ JAMB 2023: AP 30 × 40 men → **1 200 tonnes**.
- ⚡ JAMB 2026: cost rises as output rises → **diseconomies of scale**.
- ⚡ JAMB 2022: not a cause of diminishing returns → **technological innovation**.
"""

PQ['Theory of Costs and Revenue'] = r"""
- JAMB 2014: FC = N500, VC = N1 500 and Q = 50 units. Find the average cost.
  - **Formula:** \( AC = \dfrac{TC}{Q} = \dfrac{FC + VC}{Q} \)
  - **Step 1:** \( TC = 500 + 1\,500 = 2\,000 \)
  - **Step 2:** \( AC = \dfrac{2\,000}{50} = 40 \)
  - **Answer:** **N40**
- JAMB 2026: TR = N180 000 and TC = N135 000. Find the profit.
  - **Formula:** \( \text{Profit} = TR - TC \)
  - **Solution:** \( 180\,000 - 135\,000 = 45\,000 \)
  - **Answer:** **N45 000**
- JAMB 2023: The short run is the period in which ...
  - **Answer:** **at least one input is fixed** (in the long run all inputs vary).
- WAEC 2025: For a monopolist, the MR curve ...
  - **Answer:** **slopes down to the right and lies below the AR curve**.
"""

FAST['Theory of Costs and Revenue'] = r"""
- ⚡ JAMB 2014: (500 + 1 500) ÷ 50 → **N40**.
- ⚡ JAMB 2026: 180 000 − 135 000 → **N45 000**.
- ⚡ JAMB 2024: long-run equilibrium → **all costs can be varied**.
"""

PQ['Market Structures'] = r"""
- JAMB 2026: In a purely competitive industry, the demand curve faced by each firm must be ...
  - **Answer:** **perfectly price elastic** (horizontal: the firm is a price taker).
- JAMB 2025: Which is not a feature of a monopoly?
  - **Answer:** **buyers and sellers are price takers** (that is perfect competition).
- JAMB 2024: A market with few sellers and many buyers is ...
  - **Answer:** **oligopoly** (two sellers = duopoly).
- JAMB 2021: Pricing and output decisions are highly inter-dependent in ...
  - **Answer:** **oligopoly** (each firm watches its rivals: the kinked demand curve).
"""

FAST['Market Structures'] = r"""
- ⚡ JAMB 2026: perfect competition → firm's demand **perfectly elastic**.
- ⚡ JAMB 2024: few sellers → **oligopoly**.
- ⚡ JAMB 2021: inter-dependent decisions → **oligopoly**.
"""

PQ['Factors of Production and their Theories'] = r"""
- WAEC 2011: A labour force is 2.5 million and 2 million are employed. Find the unemployment rate.
  - **Formula:** \( \text{Unemployment rate} = \dfrac{\text{unemployed}}{\text{labour force}} \times 100 \)
  - **Step 1:** unemployed = 2.5 million − 2 million = 0.5 million
  - **Step 2:** \( \dfrac{0.5}{2.5} \times 100 = 20 \)
  - **Answer:** **20%**
- JAMB 2026: Which pairs of factors and rewards are correct?
  - **Answer:** **(land, rent), (capital, interest), (labour, wages)**; the entrepreneur earns **profit**.
- JAMB 2024: These are rewards for factors of production except ...
  - **Answer:** **subsidy**.
- JAMB 2023: Unemployment caused by obsolete skills is ...
  - **Answer:** **structural unemployment**.
"""

FAST['Factors of Production and their Theories'] = r"""
- ⚡ WAEC 2011: 0.5 m unemployed ÷ 2.5 m → **20%**.
- ⚡ JAMB 2026: land–rent, labour–wages, capital–interest, entrepreneur–**profit**.
- ⚡ JAMB 2023: obsolete skills → **structural** unemployment.
"""

PQ['Business Organizations'] = r"""
- JAMB 2024: In bankruptcy, owners of joint-stock companies lose ...
  - **Rule:** shareholders have **limited liability**.
  - **Answer:** **only the capital invested**.
- JAMB 2023: A public corporation is financed with ...
  - **Answer:** **taxpayers' money** (government funds).
- JAMB 2025: A consumers' co-operative society is owned by ...
  - **Answer:** **members of the society**.
- JAMB 2021: A firm is at its optimum size when ...
  - **Answer:** **it produces the greatest output at minimum cost**.
- JAMB 2026: A business unit tends to be small if the activity ...
  - **Answer:** **involves the provision of direct services** (personal attention).
"""

FAST['Business Organizations'] = r"""
- ⚡ JAMB 2024: joint-stock bankruptcy → lose **only the capital invested**.
- ⚡ JAMB 2023: public corporation → **taxpayers' money**.
- ⚡ JAMB 2022: co-operatives exist mainly to → **promote members' welfare**.
"""

NEW['Business Organizations'] = r"""
## ⚡ Spot the business unit
- **One owner, unlimited liability, small** → **sole proprietorship**.
- **2 to 20 partners**, unlimited liability (except limited partners) → **partnership**.
- **Shareholders, limited liability, separate legal entity** → **joint-stock company** (private: "Ltd"; public: "Plc").
- **Owned by members, one member one vote, profits shared by patronage** → **co-operative society**.
- **Owned and financed by government, for public service** → **public corporation**.
- Small firms survive where there are **direct personal services**, small markets and perishable goods.
"""

PQ['Industry and Industrialization'] = r"""
- JAMB 2023: An industry is ...
  - **Answer:** **a group of firms producing related goods**.
- JAMB 2025: These all determine the location of industry except ...
  - **Method:** location depends on raw materials, market, labour, power, transport, water and government policy.
  - **Answer:** **minimum wage rate** (it is the same nationwide).
- JAMB 2024: A disadvantage of localisation of industries is ...
  - **Answer:** **structural unemployment** (if the main industry declines).
- JAMB 2021: Petrochemical industries are located in Rivers State because of ...
  - **Answer:** **oil deposits** (nearness to raw materials).
"""

FAST['Industry and Industrialization'] = r"""
- ⚡ JAMB 2026: main obstacle to Nigeria's industrialisation → **inadequate infrastructure**.
- ⚡ JAMB 2022: adds most value to primary products → **processing industry**.
- ⚡ JAMB 2021: petrochemicals in Rivers State → **oil deposits**.
"""

NEW['Industry and Industrialization'] = r"""
## ⚡ One-clue answers
- **Firm** = one business unit; **industry** = all firms producing related goods.
- **Localisation** = concentration of an industry in one area: benefits are skilled labour and subsidiary industries; danger is **structural unemployment**.
- Location factors: **raw materials, market, power, labour, transport, water, government policy**.
- Nigeria's obstacles: **poor infrastructure (power)**, low capital, poor technology, importation, insecurity.
- Strategies: **import substitution**, export promotion, indigenisation (1972, 1977).
"""

PQ['National Income'] = r"""
- JAMB 2023: Find the equilibrium national income if Y = C + I + G, C = 100 + 0.75Y, I = 50 and G = 200.
  - **Step 1:** substitute: \( Y = 100 + 0.75Y + 50 + 200 \)
  - **Step 2:** collect Y: \( Y - 0.75Y = 350 \)
  - **Step 3:** \( 0.25Y = 350 \)
  - **Step 4:** \( Y = \dfrac{350}{0.25} = 1\,400 \)
  - **Answer:** **1 400**
- JAMB 2018: Y = C + I, C = 50 + 0.75Y and I = N45m. Find the equilibrium income.
  - **Step 1:** \( Y = 50 + 0.75Y + 45 \)
  - **Step 2:** \( 0.25Y = 95 \)
  - **Step 3:** \( Y = 380 \)
  - **Answer:** **N380m**
  - **Shortcut:** \( Y = \dfrac{\text{autonomous spending}}{1 - MPC} = \dfrac{95}{0.25} \).
- JAMB 2024: MPC + MPS equals ...
  - **Answer:** **one**.
- JAMB 2025: Which over-estimates national income?
  - **Answer:** **double counting** (counting intermediate goods twice).
"""

FAST['National Income'] = r"""
- ⚡ JAMB 2023: (100 + 50 + 200) ÷ (1 − 0.75) = 350 ÷ 0.25 → **1 400**.
- ⚡ JAMB 2018: (50 + 45) ÷ 0.25 → **N380m**.
- ⚡ JAMB 2024: MPC + MPS → **1**.
"""

PQ['Money and Inflation'] = r"""
- JAMB 2012: A basket of goods cost N120 in the base year and N240 in the current year. Find the price index.
  - **Formula:** \( \text{Price index} = \dfrac{\text{current cost}}{\text{base-year cost}} \times 100 \)
  - **Solution:** \( \dfrac{240}{120} \times 100 = 200 \)
  - **Answer:** **200** (prices have doubled)
- JAMB 2025: Cost-push inflation is caused by ...
  - **Answer:** **a rise in the cost of production** (demand-pull is too much money chasing too few goods).
- JAMB 2024: Holding money to take care of contingencies is ...
  - **Answer:** **the precautionary motive**.
- JAMB 2026: The precautionary demand for money is determined by ...
  - **Answer:** **the level of income** (the speculative motive depends on the interest rate).
- JAMB 2022: An example of commodity money is ...
  - **Answer:** **silver**.
"""

FAST['Money and Inflation'] = r"""
- ⚡ JAMB 2012: 240 ÷ 120 × 100 → **200**.
- ⚡ JAMB 2024: money for emergencies → **precautionary** motive (depends on income).
- ⚡ JAMB 2025: rising production costs → **cost-push** inflation.
"""

PQ['Financial Institutions'] = r"""
- JAMB 2008: The required reserve is 20% and N10 000 is deposited. Find the excess reserves.
  - **Step 1:** required reserve = \( 20\% \times 10\,000 = 2\,000 \)
  - **Step 2:** excess reserve = \( 10\,000 - 2\,000 = 8\,000 \)
  - **Answer:** **N8 000**
- JAMB 2023: An example of expansionary monetary policy by the CBN is ...
  - **Method:** expansionary policy puts more money in the banks: lower rates, lower reserves, or buying securities.
  - **Answer:** **buying Treasury securities from commercial banks**.
  - **Watch out:** lowering income tax is **fiscal**, not monetary, policy.
- JAMB 2025: The main objective of the Nigerian Industrial Development Bank is loans to ...
  - **Answer:** **manufacturers**.
- JAMB 2024: The stock exchange deals with ...
  - **Answer:** **the sale of second-hand securities**.
"""

FAST['Financial Institutions'] = r"""
- ⚡ JAMB 2008: 10 000 − 20% of 10 000 → **N8 000** excess reserves.
- ⚡ JAMB 2023: expansionary CBN policy → **buying securities** (open market operation).
- ⚡ JAMB 2025: NIDB lends to → **manufacturers**.
"""

PQ['Public Finance'] = r"""
- JAMB 2024: A government's revenue in a year is less than its expenditure. The country has a ...
  - **Rule:** revenue < expenditure → deficit; revenue > expenditure → surplus; equal → balanced.
  - **Answer:** **deficit budget**.
- JAMB 2026: The types, sources and uses of government income are the concern of ...
  - **Answer:** **public finance**.
- JAMB 2022: Fiscal policy means a change in ...
  - **Answer:** **government revenue and expenditure** to regulate the economy.
- JAMB 2023: Government redistributes income in all these ways except ...
  - **Answer:** **limited liability** (a feature of companies, not a policy tool).
- JAMB 2025: A rise in government expenditure can lead to ...
  - **Answer:** **higher inflation**.
"""

FAST['Public Finance'] = r"""
- ⚡ JAMB 2024: revenue < expenditure → **deficit budget**.
- ⚡ JAMB 2022: fiscal policy → **government revenue and spending** (monetary policy → money supply and interest rates).
- ⚡ JAMB 2023: not a redistribution tool → **limited liability**.
"""

PQ['Economic Growth and Development'] = r"""
- JAMB 2026: The national income measure used to compare living standards among nations is ...
  - **Formula:** \( \text{per capita income} = \dfrac{\text{national income}}{\text{population}} \)
  - **Answer:** **per capita income**.
- JAMB 2025: A country is described as developing if ...
  - **Answer:** **its income per head is low**.
- JAMB 2022: Which will not lead to economic growth?
  - **Answer:** **massive importation of consumer goods** (importing capital goods helps growth).
- JAMB 2021: Mono-product economies are those that ...
  - **Answer:** **produce one main commodity** (e.g. Nigeria and crude oil).
"""

FAST['Economic Growth and Development'] = r"""
- ⚡ JAMB 2024: compare living standards of Nigeria and Ghana → **per capita income**.
- ⚡ JAMB 2022: not growth → **importing consumer goods**.
- ⚡ JAMB 2021: mono-product → **one main commodity**.
"""

PQ['International Trade'] = r"""
- JAMB 2000: The import price index is 50 and the export price index is 70. Find the terms of trade.
  - **Formula:** \( \text{TOT} = \dfrac{\text{index of export prices}}{\text{index of import prices}} \times 100 \)
  - **Solution:** \( \dfrac{70}{50} \times 100 = 140 \)
  - **Answer:** **140%** (favourable, because it is above 100)
- JAMB 2022: Nations engage in external trade because of differences in ...
  - **Answer:** **comparative cost** (David Ricardo).
- JAMB 2025: The balance of trade is ...
  - **Answer:** the relationship between a country's **visible exports and imports**.
- JAMB 2023: A tariff is a tax on ...
  - **Answer:** **imported goods**.
- JAMB 2024: With a balance of payments surplus, the best option is to ...
  - **Answer:** **increase its foreign reserves**.
"""

FAST['International Trade'] = r"""
- ⚡ JAMB 2000: 70 ÷ 50 × 100 → **140%**.
- ⚡ JAMB 2022: basis of trade → **comparative cost**.
- ⚡ JAMB 2025: balance of trade → **visible** exports and imports only.
"""

PQ['International Economic Organizations'] = r"""
- JAMB 2025: In which form of integration is each member free to set its own duties against non-members?
  - **Rule:** **free trade area** = no tariffs among members, own tariffs against outsiders; **customs union** = free trade + a common external tariff; **common market** = customs union + free movement of labour and capital.
  - **Answer:** **free trade area**.
- JAMB 2024: A function of UNCTAD is to ...
  - **Answer:** **increase the share of less developed countries in world trade**.
- JAMB 2022: The IBRD (World Bank) performs all these functions except ...
  - **Answer:** **reducing tariffs among members** (that was GATT, now the WTO).
- JAMB 2021: Under the ECOWAS protocol, a Nigerian can stay in Ghana without a visa for ...
  - **Answer:** **90 days**.
"""

FAST['International Economic Organizations'] = r"""
- ⚡ JAMB 2025: own tariffs against outsiders → **free trade area**.
- ⚡ JAMB 2022: World Bank does not → **reduce tariffs** (WTO does).
- ⚡ JAMB 2021: ECOWAS visa-free stay → **90 days**.
"""

PQ['Agriculture in Nigeria'] = r"""
- JAMB 2026: As a country develops, the percentage of labour in agriculture ...
  - **Answer:** **decreases steadily** (workers move to industry and services).
- JAMB 2025: The poorer the country, the larger the share of labour in ...
  - **Answer:** **agriculture**.
- JAMB 2022: The main objective of marketing boards was to ...
  - **Answer:** **stabilise the incomes of cash-crop farmers**.
- WAEC 2021: Government can increase farmers' incomes by ...
  - **Answer:** **fixing minimum (guaranteed) prices**.
- JAMB 2023: West African economies depend mainly on ...
  - **Answer:** **primary products**.
"""

FAST['Agriculture in Nigeria'] = r"""
- ⚡ JAMB 2026: development → share of labour in agriculture **falls**.
- ⚡ JAMB 2022: marketing boards → **stabilise farmers' incomes**.
- ⚡ WAEC 2021: raise farmers' incomes → **minimum prices**.
"""

NEW['Agriculture in Nigeria'] = r"""
## ⚡ One-clue answers
- Agriculture's roles: **food, raw materials, employment, foreign exchange, market for industry**.
- Problems: **land tenure, poor finance, crude tools, poor storage, pests, poor transport, rural-urban drift**.
- Programmes: **OFN (1976)**, **Green Revolution (1980)**, **River Basin Authorities**, **ADPs**, **Bank of Agriculture**.
- Marketing boards → **stabilise prices and farmers' incomes** (abolished 1986 under SAP).
- Poorer country → **more** of its labour in agriculture.
"""

PQ['Natural Resources and the Nigerian Economy'] = r"""
- JAMB 2022: Mining contributes 60% of a GDP of USD 540. Find its contribution.
  - **Solution:** \( 60\% \times 540 = 0.6 \times 540 = 324 \)
  - **Answer:** **USD 324.00**
- JAMB 2025: The full meaning of OPEC is ...
  - **Answer:** **Organization of the Petroleum Exporting Countries** (1960; Nigeria joined in 1971).
- JAMB 2024: Which is not an objective of OPEC?
  - **Answer:** **establishing refineries in all member states**.
- JAMB 2021: A petroleum "glut" means ...
  - **Answer:** **an oversupply of petroleum**.
- WAEC 2023: Which is a non-renewable natural resource?
  - **Answer:** **coal** (rubber, oil palm and cocoa can be replanted).
"""

FAST['Natural Resources and the Nigerian Economy'] = r"""
- ⚡ JAMB 2022: 0.6 × 540 → **USD 324**.
- ⚡ JAMB 2021: oil glut → **oversupply**.
- ⚡ WAEC 2023: non-renewable → **coal**.
"""

NEW['Natural Resources and the Nigerian Economy'] = r"""
## ⚡ One-clue answers
- Non-renewable → **crude oil, coal, tin, natural gas**; renewable → **forests, crops, fish, water**.
- Oil found at **Oloibiri, 1956**; Nigeria joined **OPEC in 1971** (OPEC founded **1960**).
- Over-dependence on oil → **mono-product economy**, neglect of agriculture, exposure to price falls ("**glut**").
- Multinationals' role → **oil prospecting and marketing**.
- Coal at **Enugu**; tin at **Jos**; limestone for cement.
"""

PQ['Population'] = r"""
- JAMB 2018: Nigeria has 180 million people on 923 768 sq km. Find the population density.
  - **Formula:** \( \text{density} = \dfrac{\text{population}}{\text{land area}} \)
  - **Solution:** \( \dfrac{180\,000\,000}{923\,768} \approx 195 \)
  - **Answer:** **195 people per sq km**
- JAMB 2024: A school has 600 students and 60% are in JSS. How many are in SSS?
  - **Step 1:** SSS share = 100% − 60% = 40%
  - **Step 2:** \( 0.4 \times 600 = 240 \)
  - **Answer:** **240**
- JAMB 2025: Net migration is the difference between ...
  - **Answer:** **immigrants and emigrants**.
- JAMB 2026: An ageing population is one ...
  - **Answer:** **in which the number of old persons is increasing**.
"""

FAST['Population'] = r"""
- ⚡ JAMB 2018: 180 m ÷ 923 768 → **195 per sq km**.
- ⚡ JAMB 2024: 40% of 600 → **240**.
- ⚡ JAMB 2025: net migration → **immigrants − emigrants**.
"""
