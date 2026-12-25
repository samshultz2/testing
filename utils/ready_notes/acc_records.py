"""Accounting notes, part 4: control accounts, incomplete records, manufacturing accounts.
N = {topic: body}."""

N = {}

N['Control Accounts'] = r"""
## Meaning
- A **control account** (also called a **total account**) summarises in totals all the individual accounts in a ledger. Its balance should equal the **total of the individual balances** in that ledger, so the ledger becomes **self-balancing**.
- **Sales ledger control account** = **total debtors account** (debtors ledger control). Its balance at the year end is **total trade debtors**.
- **Purchases ledger control account** = **total creditors account** = **bought ledger control** (creditors ledger control). Its credit balance (e.g. ₦525,000) is **what the business owes its suppliers** at that date.

## Sales ledger control account
- **Debit side**: balance b/d (debit), **credit sales** (from the **sales day book**), **dishonoured cheques**, interest charged to customers, refunds to customers, bills receivable dishonoured, balance c/d (credit balances).
- **Credit side**: balance b/d (credit), **cash and cheques received** (from the **cash book**), **discount allowed**, **returns inwards**, **bad debts written off**, **bills receivable** received, **contra (set-off)** against the purchases ledger, balance c/d.
- Provision for doubtful debts is **normally not** entered in a control account (it is a separate account). Where a question insists on a side, it is the **credit side of the sales ledger control account**.
- A dishonoured customer's cheque: **credit bank, debit the customer and debit the control account**.

## Purchases ledger control account
- **Credit side**: balance b/d, **credit purchases** (from the **purchases journal**), **cash refunds from suppliers**, interest charged by suppliers, balance c/d (debit balances).
- **Debit side**: **cash paid to creditors**, **discount received**, **returns outwards**, **bills payable**, contra (set-off with the sales ledger), **balance c/d**.
- So items of the bought ledger control include **discount received, returns outwards and purchases**.

## Purposes
- Check the **arithmetical accuracy** of postings from the subsidiary books into the ledgers.
- **Locate (localise) errors** to a particular ledger.
- Help **detect fraud** and act as an **internal check** on ledger clerks; a powerful control over the sales ledger is the **total debtors account**.
- Provide **quick totals of debtors and creditors** for **interim financial statements**.
- Find **missing figures** (credit sales, credit purchases) in incomplete records.
- They do **not** determine profit or loss.

## Calculations
- **Credit sales** = Receipts from debtors + Discount allowed + Returns in + Bad debts + Closing debtors − Opening debtors.
  - Opening ₦8,000, closing ₦15,000, collections ₦36,000 → **₦43,000**.
  - Opening ₦25,000, cheques received ₦255,000, closing ₦15,000 → **₦245,000**.
  - Opening ₦4,000, cash ₦8,500, bad debts ₦350, discount allowed ₦500, closing ₦1,500 → **₦6,850**.
- **Credit purchases** = Payments + Discount received + Returns out + Closing creditors − Opening creditors.
  - Payments ₦12,250, opening ₦550, closing ₦830 → **₦12,530** (and the balance-sheet creditors figure is ₦830).
  - Opening ₦4,600, closing ₦5,250, paid ₦26,500, discount ₦130 → **₦27,280**.
  - Opening ₦45,600 credit, closing ₦72,600, payments ₦437,000, discount ₦18,600 → **₦482,600**.
- **Closing balance**: purchases ledger opening ₦4,000 + credit purchases ₦25,000 − returns outwards ₦6,000 = **₦23,000**; sales ledger opening ₦6,000 + credit sales ₦10,000 − discount allowed ₦1,000 − returns in ₦2,000 = **₦13,000**.

## Contra (set-off)
- When a customer is also a supplier, the amounts are **set off**: debit purchases ledger control, credit sales ledger control. In the sales ledger control the contra is on the **credit side**.

## Common traps
- **Control account = total account; self-balancing.**
- **Credit sales are debited in sales ledger control; cash received credited.**
- **Credit purchases are credited in purchases ledger control.**
- **Discount allowed: credit of SLCA; discount received: debit of PLCA.**
- **Contra is credited in SLCA and debited in PLCA.**
- **Purchases = payments + closing creditors − opening creditors.**

## Quick revision
- Meaning and names of control accounts.
- Items in the sales and purchases ledger control accounts.
- Purposes.
- Finding credit sales and purchases.

=== Easy ways to remember ===
## In one minute
- **Debtors: what increases them on the debit; what reduces them on the credit.**
- **Creditors: the mirror image.**

=== Step: Sales ledger control ===
## Total debtors 🧠 "Sold on credit, debit it"
- Debit the opening balance, credit sales, dishonoured cheques and interest charged.
- Credit cash received, discount allowed, returns inwards, bad debts and contra.
- The closing balance is total trade debtors.
- Credit sales equal receipts plus deductions plus closing debtors less opening debtors.

=== Step: Purchases ledger control ===
## Total creditors 🧠 "Bought on credit, credit it"
- Credit the opening balance, credit purchases and refunds from suppliers.
- Debit payments, discount received, returns outwards, bills payable and contra.
- The credit balance is what the business owes suppliers.
- Credit purchases equal payments plus closing creditors less opening creditors.

=== Step: Why we keep them ===
## Control 🧠 "Check, Locate, Prevent, Total"
- They check the arithmetic of the ledgers.
- They locate errors to one ledger.
- They help prevent fraud by ledger clerks.
- They give quick totals of debtors and creditors for interim accounts.

## Quick summary
- Sales ledger control.
- Purchases ledger control.
- Purposes and calculations.
"""

N['Incomplete Records and Single Entry'] = r"""
## Meaning
- **Single entry** is a system in which **only one aspect** of a transaction is recorded. The simplest form keeps a **cash book and personal accounts** of debtors and creditors. A business keeping only personal accounts is on single entry.
- **Incomplete records** are records not kept fully on double entry principles.
- Difference: **double entry rests on the dual aspect concept; single entry does not**.

## Advantages and shortcomings of single entry
- Advantage: **simplicity** in operation, cheap, suits small traders.
- Shortcomings: **no trial balance**, so arithmetic cannot be checked; profit cannot be found accurately; no nominal or real accounts; errors and fraud go undetected; not accepted for tax without adjustment; incomplete classification and recording.

## Statement of affairs
- A **statement of affairs** is a **list of assets and liabilities at a particular date** used to find the **capital** — like a balance sheet drawn from incomplete records. It is prepared to **ascertain the trader's capital**.
- The **starting point** in producing accounts from incomplete records is an **opening statement of affairs**. Items entered are assets (fixtures and fittings, stock, debtors, cash) and liabilities (creditors, accruals). **Net profit is not needed** to prepare it.
- Capital = Assets − Liabilities. Example: assets ₦17,200 − liabilities ₦5,120 = **₦12,080**.

## Profit by comparing capitals
- **Profit = Closing capital − Opening capital + Drawings − Additional capital**.
- Examples:
  - Capital ₦250,000 → ₦400,000, drawings ₦15,000 → profit **₦165,000**.
  - Opening ₦50,000, closing ₦64,000, drawings ₦16,000 → **₦30,000**.
  - Opening ₦3,250, closing ₦6,250, additional capital ₦1,000 → **₦2,000 profit**.
  - Opening ₦20,000, closing ₦30,000, drawings ₦3,000, new capital ₦8,000 → **₦5,000**.
  - Opening capital ₦61,600 (shop ₦54,000 + stock ₦7,600), profit ₦22,100, closing ₦73,800 → drawings = 61,600 + 22,100 − 73,800 = **₦9,900**.
- If closing capital is less than opening capital (after adjusting), there is a **loss**.

## Converting incomplete records to final accounts
1. Prepare the **opening statement of affairs** to find opening capital.
2. Prepare a **cash and bank summary** to find missing figures (e.g. cash drawings, opening cash).
3. Use **total debtors and total creditors accounts** to find **credit sales and credit purchases**.
4. Adjust expense accounts for accruals and prepayments; the balancing figures on income and expense accounts go to the **profit and loss account**.
5. Prepare the trading and profit and loss account and the closing balance sheet; **fixed assets** appear as brought-forward figures less depreciation.
- A **trading account cannot be prepared until sales and purchases are established**. Records must be **converted to double entry** to give full information.
- Investigate the **nature of trading activities and the basis on which goods are sold** (mark-up or margin).

## Mark-up and margin
- **Mark-up** = gross profit as a % of **cost**; **margin** = gross profit as a % of **sales**.
- Sales ₦12,000 with mark-up 25% → cost = 12,000 ÷ 1.25 = **₦9,600** (gross profit ₦2,400).
- Converting: mark-up 25% = margin 20%; mark-up 33⅓% = margin 25%. Margin = mark-up ÷ (100 + mark-up).
- Purchases from a margin: cost of sales = sales × (1 − margin); purchases = cost of sales + closing stock − opening stock.

## Common traps
- **Statement of affairs finds capital.**
- **Profit = closing − opening + drawings − new capital.**
- **Single entry has no trial balance.**
- **Mark-up is on cost; margin is on sales.**
- **Missing sales come from the total debtors account.**

## Quick revision
- Single entry and its weaknesses.
- Statement of affairs.
- Profit from capital comparison.
- Conversion steps.
- Mark-up and margin.

=== Easy ways to remember ===
## In one minute
- **P = C − O + D − N (Close minus Open plus Drawings minus New capital).**
- **Mark-up on Cost, Margin on Money taken (sales).**

=== Step: Single entry ===
## Half records 🧠 "One side only"
- Single entry records only one aspect, usually a cash book and personal accounts.
- It is simple but gives no trial balance.
- Profit cannot be found exactly and errors go unseen.
- Double entry uses the dual aspect concept; single entry does not.

=== Step: Statement of affairs ===
## Find the capital 🧠 "Have less owe"
- A statement of affairs lists assets and liabilities at a date.
- Capital is assets less liabilities.
- The opening statement of affairs is the starting point.
- Profit is closing capital less opening capital plus drawings less new capital.

=== Step: Building the accounts ===
## Fill the gaps 🧠 "Cash, Control, Convert"
- A cash summary finds missing cash figures such as drawings.
- Total debtors and total creditors accounts find credit sales and purchases.
- Mark-up is profit on cost and margin is profit on sales.
- Then prepare the trading, profit and loss account and balance sheet.

## Quick summary
- Single entry.
- Statement of affairs.
- Conversion and mark-up.
"""

N['Manufacturing Accounts'] = r"""
## Purpose
- A **manufacturing account** is prepared by a firm that makes goods, to find the **cost of production** (cost of goods manufactured). The trading account then finds gross profit; the difference is that the manufacturing account is **concerned with the cost of production**.
- In a manufacturer's trading account, the **cost of goods produced** takes the place of purchases (any purchases of finished goods are **shown separately**).

## Elements of cost
- **Direct materials** — materials that form part of the product (e.g. **cement and sand** for blocks, plus **carriage inwards** on them).
- **Direct labour** — wages of workers who make the product (**factory workers' wages**).
- **Direct expenses** — e.g. **royalties**, hire of special equipment.
- **Prime cost** = direct materials + direct labour + direct expenses. Costs that are **directly traceable** to the goods. Example: ₦2,500 + ₦5,000 + ₦1,000 = **₦8,500**; ₦10,000 + ₦5,000 + ₦2,000 = **₦17,000**.
- **Factory overheads** (**indirect costs**) — costs incidental to production but not part of the product: indirect wages, **factory rent**, factory power and lighting, **depreciation of plant and machinery**, **lubricating oil and spare parts** (indirect expenses), supervisors' salaries, factory insurance. Example: depreciation ₦1,600 + factory rent ₦650 + indirect wages ₦695 + general indirect expenses ₦726 + lubricants and others → total overhead ₦5,256 in the bank question.
- Depreciation of factory equipment is **not** part of prime cost.

## Layout
- **Raw materials consumed** = Opening stock of raw materials + Purchases + Carriage inwards − Returns outwards − Closing stock of raw materials.
- + Direct labour + Direct expenses = **Prime cost**.
- + **Factory overheads** = Factory cost (total manufacturing cost).
- + **Opening work-in-progress** − **Closing work-in-progress** = **Cost of goods manufactured (production cost)**.
- **Factory cost of production = prime cost + factory overhead**; so factory cost − prime cost = **overhead**.
- **Work-in-progress** is the value of **partly finished goods**. Closing WIP is **deducted**; understating it **overstates** the cost of goods manufactured.

## Transfer to the trading account
- Entry: **credit manufacturing account, debit trading account** with the cost (or market value) of goods produced.
- If goods are transferred at **market value**, the difference between market value and cost is **manufacturing profit**, **credited to the profit and loss account** (a gross loss on manufacturing is debited to profit and loss). A provision for unrealised profit is made on finished stock.

## Items that are NOT in the manufacturing account
- **Selling and distribution expenses**, **administrative overheads** (office salaries, **depreciation of office machines**), **finance expenses** — these go to the **profit and loss account**.
- Expenses shared between factory and office (e.g. a vehicle used for both, rent of a whole building) are **apportioned** between the manufacturing account and the profit and loss account.

## Cost terms
- **Conversion cost** = direct labour + factory overhead.
- **Variable costs** change in proportion to output; **fixed costs** stay the same for a given **period and level of activity**.
- **Service costs** — costs of departments supporting production (maintenance, stores).
- **Cost apportionment** shares **common costs among cost centres**. Costs can be classified by **ease of traceability, degree of averaging and timing of charges**.
- Four broad classes of overheads: **production, selling, distribution and administration**.
- **Contribution** = sales revenue − variable costs.

## Common traps
- **Prime cost = direct material + direct labour + direct expenses.**
- **Lubricating oil and spare parts are indirect expenses (overheads).**
- **Office depreciation and selling costs go to profit and loss.**
- **Add opening WIP, deduct closing WIP.**
- **Manufacturing profit goes to profit and loss.**
- **Transfer: credit manufacturing, debit trading.**

## Quick revision
- Purpose of the manufacturing account.
- Elements of cost.
- Layout from raw materials to cost of production.
- Transfer and manufacturing profit.
- Cost terms.

=== Easy ways to remember ===
## In one minute
- **Materials + Labour + Direct expenses = Prime.**
- **Prime + Overheads ± WIP = Production cost.**

=== Step: Prime cost ===
## Direct costs 🧠 "M-L-E"
- Raw materials consumed are opening stock plus purchases and carriage in, less returns and closing stock.
- Add direct labour of factory workers.
- Add direct expenses such as royalties.
- The total is prime cost, the costs traceable to the product.

=== Step: Overheads and WIP ===
## Indirect costs 🧠 "Rent, Power, Oil, Wear"
- Factory overheads include factory rent, power, lubricating oil, spare parts and depreciation of plant.
- Prime cost plus factory overhead gives factory cost.
- Add opening work-in-progress and deduct closing work-in-progress.
- The result is the cost of goods manufactured.

=== Step: After the factory ===
## Hand over 🧠 "Credit factory, debit trading"
- Goods produced are credited to manufacturing and debited to trading.
- At market value the extra is manufacturing profit for profit and loss.
- Selling, administration and finance costs stay in profit and loss.
- Shared costs such as one vehicle for factory and office are apportioned.

## Quick summary
- Prime cost.
- Overheads and work-in-progress.
- Transfer to trading.
"""
