"""Commerce: memory lines (mnemonics, catchy phrases, short sentences) put at the
end of the full-notes section they help recall: {topic: {section heading: md}}."""


def _r(*lines):
    return '\n'.join('- 🧠 **Remember:** ' + x for x in lines)


MN = {
    'Commerce': {
        'Meaning and scope of commerce': _r(
            '"**Commerce = Trade + Aids; trade is only half the story.**"',
            'Aids to trade: "**BIT CAW**": Banking, Insurance, Transport, Communication, Advertising, Warehousing (and tourism).'),
        'Functions (importance) of commerce': _r('"**Commerce Carries goods from the Maker to the Mouth.**"'),
        'Goods and services': _r('"**Goods you can Grab; services you can only Sense (feel).**"'),
    },
    'Occupation': {
        'Types of occupation': _r(
            '"**Industry Makes, Commerce Moves, Services Serve.**"',
            'Industrial: "**Extract it, Make it, Build it**": extractive, manufacturing, construction.'),
        'Factors that determine choice of occupation': _r(
            '"**I CAN EARN**": Interest, Capital, Ability, Nature (environment), Education, Age, Reward, Need.'),
    },
    'Production': {
        'Factors of production, their characteristics and rewards': _r(
            '"**Rich Women Invest Profitably**": Rent (land), Wages (labour), Interest (capital), Profit (entrepreneur).',
            '"**Land is fixed, Labour is human, Capital is man-made, the Entrepreneur takes the risk.**"'),
        'Division of labour and specialisation': _r(
            '"**Split the job, speed the job, but bore the worker**": more output, more skill, but monotony.'),
        'Types (stages) of production': _r('"**Primary Pulls out, Secondary Shapes, Tertiary Takes it to you.**"'),
    },
    'Trade': {
        'Meaning and classification of trade': _r(
            '"**Home trade stays Home (wholesale, retail); Foreign trade Flies out (import, export, entrepôt).**"'),
        'Wholesale trade': _r('"**The wholesaler is the Middle man who Breaks bulk.**"'),
        'Basic issues: balance of trade, balance of payments, counter trade': _r(
            '"**Balance of Trade = Things (visible goods) only; Balance of Payments = Everything (visible + invisible + capital).**"'),
        'Procedures and documents in export, import and entrepôt trade': _r(
            '"**Bill of Lading for the sea (Boat), Airway bill for the Air.**"',
            '"**Entrepôt = Enter and Exit**" (import, then re-export).'),
        'Regional economic integration (ECOWAS)': _r(
            '"**Free trade area Frees inside; Customs union adds a Common wall; Common market adds Moving people and money.**"'),
    },
    'Purchase and Sale of Goods': {
        'Procedure and documents in buying and selling': _r(
            '"**Every Quiet Owner Asks Daily If Charges Seem Right**": Enquiry, Quotation, Order, Advice note, Delivery note, Invoice, Credit/debit note, Statement, Receipt.',
            '"**Debit note = Demand more (undercharged); Credit note = Cut the bill (overcharged or returns).**"'),
        'Terms of trade (sale)': _r(
            '"**F.O.B. = Fees Onto the Boat paid; C.I.F. = Cost, Insurance, Freight all paid to your port.**"',
            '"**Trade discount for Trading in bulk; Cash discount for Cash paid early.**"'),
        'Means of payment': _r('"**Open cheque = Over the counter; Crossed cheque = Into the account only.**"'),
    },
    'Money': {
        'Evolution of money': _r('"**Barter → Commodity → Metal → Paper → Bank (cheque) → Electronic.**"'),
        'Qualities (characteristics) of good money': _r(
            '"**DAD PHS**": Durability, Acceptability, Divisibility, Portability, Homogeneity, Scarcity.'),
        'Functions of money': _r(
            '"**My Uncle Saves Shillings**": Medium of exchange, Unit of account, Store of value, Standard of deferred payment.'),
        'Value of money and inflation': _r('"**Inflation: too much money chasing too few goods; prices Up, value Down.**"'),
    },
    'Aids-to-Trade': {
        'Insurance': _r(
            '"**Ugo Is In Charge of Small Policies**": Utmost good faith, Insurable interest, Indemnity, Contribution, Subrogation, Proximate cause.',
            '"**Life is Assured (it will surely end); property is Insured (it may be lost).**"'),
        'Banking': _r(
            'Central bank: "**Banker to Banks and Government, Boss of the money supply.**"',
            '"**Commercial banks: Accept deposits, Advance loans, Agent for customers.**"'),
        'Transportation': _r('"**Road is Flexible, Rail is Bulky, Air is Fast, Sea is Cheap, Pipeline is for fluids.**"'),
        'Warehousing': _r('"**Warehousing bridges Time; Transport bridges Place.**"'),
        'Advertising': _r('"**AIDA**": Attention, Interest, Desire, Action.'),
    },
    'Business Units': {
        'Sole proprietorship (one-man business, sole trader)': _r('"**Sole trader Stands alone: all the profit, all the risk.**"'),
        'Partnership': _r('"**Partners Pair up, 2 to 20; a Sleeping partner only Supplies money.**"'),
        'Limited liability companies': _r(
            '"**Memorandum Meets the outside world; Articles Arrange the inside.**"',
            'Paid on liquidation: "**Creditors, Debentures, Preference, Ordinary**": "**Can Daddy Pay Ours?**"'),
        'Co-operative societies': _r('"**Co-op Counts heads, not shares**": one member, one vote.'),
        'Public corporations (public enterprises)': _r('"**Privatise = sell to Private hands; Commercialise = run for profit but still government\'s.**"'),
    },
    'Financing Business': {
        'Sources of finance': _r('"**Short-term = Short breath (overdraft, trade credit); Long-term = Long life (shares, debentures, mortgage).**"'),
        'Types of capital': _r(
            '"**Working capital = What I have now − What I owe soon.**"',
            'Share capital ladder: "**All Investors Call Pay**": Authorised ≥ Issued ≥ Called-up ≥ Paid-up.'),
        'Calculations (⚡ past-question style)': _r('"**Mark-up looks at cost; Margin looks at sales.**"'),
    },
    'Trade Associations': {
        "Trade and manufacturers' associations": _r('"**MAN = Manufacturers Association of Nigeria: makers only.**"'),
        'Chambers of Commerce': _r('"**Chamber = every business in the Area; it runs the trade Fair.**"'),
        'Forms of business combination (integration)': _r(
            '"**Cartel Cooperates but stays separate; Trust Totally merges.**"',
            '"**Horizontal = same Height (stage); Vertical = up and down the chain.**"'),
    },
    'Stock Exchange': {
        'Types of securities': _r(
            '"**Shares Share profit and risk; Debentures are Debts with fixed interest; Gilt-edged = Government, safest.**"'),
        'Speculation': _r(
            '"**Bull tosses prices Up; Bear swipes them Down; Stag Snatches new issues; Lame duck can\'t pay.**"'),
        'Procedure of transactions': _r('"**Cum = Comes with dividend; Ex = Excludes it. Put = Push away (sell); Call = Collect (buy).**"'),
    },
    'Elements of Business Management': {
        'Meaning and functions of management': _r(
            '"**Please Organise Staff, Direct, CO-ordinate, Report and Budget**": POSDCORB.'),
        'Principles of management': _r('"**One boss per worker (unity of command), a few workers per boss (span of control).**"'),
        'Business resources (the "5 Ms")': _r('"**Men, Money, Materials, Machines, Management**" (some books say Markets).'),
    },
    'Elements of Marketing': {
        'The marketing mix (the 4 Ps)': _r('"**People Pay for Products they Prefer**": Product, Price, Place, Promotion.'),
        'The marketing concept': _r('"**Make what you can sell, not sell what you can make.**"'),
        'Market segmentation': _r('"**GDPB**": Geographic, Demographic, Psychographic, Behavioural: "**Good Dogs Play Ball**".'),
    },
    'Legal Aspects of Business': {
        'Contract': _r(
            '"**Only A Clever Contract Can Last**": Offer, Acceptance, Consideration, Capacity, Consent, Legality.',
            'Ended by "**PABFL**": Performance, Agreement, Breach, Frustration, Lapse of time: "**Please Avoid Breaking Firm Laws**".'),
        'Agency': _r('"**The Principal Picks, the Agent Acts.**"'),
        'Sale of Goods Act and Hire Purchase Act': _r('"**Hire purchase: Hold it now, Have it (own it) after the last instalment.**"'),
        'Regulatory agencies': _r('"**SON Sets standards; NAFDAC guards Food And Drugs; SEC watches Shares.**"'),
    },
    'Commodity Exchange': {
        'Speculation and hedging': _r('"**Hedgers Hide from risk; Speculators Seek it.**"'),
        'Types of tradable commodities': _r('"**Soft = Grown (cocoa, coffee); Hard = Dug (metals, crude oil).**"'),
        'Methods of trading': _r('"**Spot = now; Futures = later, price fixed now.**"'),
    },
    'Business Environment and Social Responsibility': {
        'The business environment': _r(
            '"**PESTLE**": "**Politicians Eat Spicy Treats Late Evenings**": Political, Economic, Social, Technological, Legal, Ecological.'),
        'Indigenisation policy': _r('"**Indigenise = put ownership in the hands of Indigenes.**"'),
        'Social responsibility of business': _r('"**Customers, Community, Workers, Government: a good firm Cares for all four.**"'),
        'Pollution': _r('"**Air, Water, Land, Noise: AWLN, \'A Wise Lady Notices\'.**"'),
    },
}
