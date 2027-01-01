r"""Accounting (Principles of Accounts) formula and fact sheet: every JAMB
syllabus topic (the headings match the coded topics in
utils/ready_notes/accounting.py PLAN). Each formula says what its terms mean;
"⚡ Shortcut:" gives the fastest exam route where one exists. Money in ₦.
"""

BODY = r"""
## Nature and Significance of Book Keeping and Accounting
- **Book-keeping** records transactions; **accounting** records, classifies, summarises, interprets and communicates them
- **Users of accounts:** owners, managers, creditors, lenders, government (tax), employees, investors
- **Concepts:** business entity (the business is separate from its owner) · going concern · money measurement · historical cost · realisation · accruals (matching) · consistency · prudence (conservatism) · materiality · duality ⚡ Shortcut: "expected losses now, gains only when realised" = prudence; "income and expenses of the same period" = accruals
- **Qualities of information:** relevance, reliability, comparability, understandability

## Principles of Double Entry
- **Accounting equation:** \( \text{Assets} = \text{Capital} + \text{Liabilities} \) ⚡ Shortcut: capital \( = \) assets − liabilities; every transaction keeps the equation balanced
- **Rules:** debit the receiver, credit the giver · debit assets and expenses, credit liabilities, capital and income ⚡ Shortcut: "DEAD CLIC" — Debit: Expenses, Assets, Drawings · Credit: Liabilities, Income, Capital
- **Trial balance:** total debits = total credits; it does NOT find errors of omission, commission, principle, original entry, complete reversal or compensating errors ⚡ Shortcut: an error that makes the trial balance disagree goes to a suspense account
- **Books of original entry:** sales day book, purchases day book, returns books, cash book, journal (for unusual entries, corrections, opening entries)

## Ethics, Professional and Regulatory Bodies in Accounting
- **Nigerian bodies:** ICAN (Institute of Chartered Accountants of Nigeria, 1965) · ANAN (Association of National Accountants of Nigeria, 1979) · FRCN (Financial Reporting Council of Nigeria, replaced NASB in 2011)
- **Standards:** IFRS (International Financial Reporting Standards) now used in Nigeria · IPSAS for the public sector ⚡ Shortcut: private sector → IFRS, public sector → IPSAS
- **Ethics:** integrity, objectivity, professional competence, confidentiality, professional behaviour
- **Others:** CITN (tax), ABWA (Association of Accountancy Bodies in West Africa), IFAC (international)

## Cash Book
- **Columns:** cash and bank on both sides (two-column); add discount columns (three-column) · debit = money in, credit = money out
- **Discounts:** discount allowed (debit side, an expense) · discount received (credit side, income) ⚡ Shortcut: discount columns are totalled and posted, not balanced
- **Contra entry:** cash paid into the bank or withdrawn from the bank for office use — both sides, marked "c"
- **Petty cash (imprest):** amount to restore = amount spent in the period ⚡ Shortcut: imprest − balance left = reimbursement

## Bank Transactions and Reconciliation Statements
- **Balance per cash book → balance per bank statement:** add unpresented cheques, subtract uncredited (lodgements not yet credited) ⚡ Shortcut: starting from the cash book: "add back cheques not yet presented, take away deposits not yet credited"
- **Update the cash book first** for items only on the statement: bank charges, standing orders, direct debits (credit side) · credit transfers, dividends received, interest (debit side)
- **Dishonoured cheque:** credit the cash book (bank column) and debit the customer again
- **Overdraft:** a credit balance in the cash book; a debit balance on the bank statement

## Final Accounts of a Sole Trader/Proprietor
- **Cost of sales:** \( \text{opening stock} + \text{purchases} + \text{carriage inwards} - \text{returns outwards} - \text{closing stock} \) ⚡ Shortcut: carriage inwards goes to the trading account; carriage outwards is a profit and loss expense
- **Gross profit:** \( \text{net sales} - \text{cost of sales} \) · net sales = sales − returns inwards
- **Net profit:** \( \text{gross profit} + \text{other income} - \text{expenses} \)
- **Adjustments:** accrued expense → add to the expense, show as a current liability · prepaid expense → subtract, show as a current asset · provision for doubtful debts → charge the increase only
- **Balance sheet:** capital at end \( = \) opening capital \( + \) net profit \( + \) extra capital \( - \) drawings
- **Working capital:** \( \text{current assets} - \text{current liabilities} \)
- **Mark-up and margin:** mark-up \( = \dfrac{GP}{\text{cost}} \times 100 \) · margin \( = \dfrac{GP}{\text{sales}} \times 100 \) ⚡ Shortcut: mark-up \( \tfrac{a}{b} \) → margin \( \tfrac{a}{a + b} \) (25% mark-up = 20% margin)
- **Ratios:** current ratio \( = \dfrac{CA}{CL} \) · quick (acid-test) ratio \( = \dfrac{CA - \text{stock}}{CL} \) · stock turnover \( = \dfrac{\text{cost of sales}}{\text{average stock}} \), average stock \( = \dfrac{\text{opening} + \text{closing}}{2} \) · return on capital employed \( = \dfrac{\text{net profit}}{\text{capital employed}} \times 100 \)
- **Depreciation:** straight line \( = \dfrac{\text{cost} - \text{residual value}}{\text{useful life}} \) · reducing balance \( = \text{rate} \times \text{net book value} \) ⚡ Shortcut: reducing balance NBV after \(n\) years \( = \text{cost} \times (1 - r)^n \)
- **Debtors' and creditors' days:** \( \dfrac{\text{debtors}}{\text{credit sales}} \times 365 \) · \( \dfrac{\text{creditors}}{\text{credit purchases}} \times 365 \)

## Stock Valuation
- **Rule:** lower of cost and net realisable value (prudence) · NRV = selling price − costs to complete and sell
- **Methods:** FIFO (first in, first out: closing stock at latest prices) · LIFO (last in, first out; not allowed by IFRS) · simple average · weighted average \( = \dfrac{\text{total cost of stock}}{\text{total units}} \) after each purchase ⚡ Shortcut: when prices are rising, FIFO gives the highest closing stock and the highest profit
- **Effect of errors:** closing stock overstated → profit overstated (this year), understated next year
- **Stock lost in a fire:** estimate cost of sales from the margin, then stock lost \( = \) opening stock + purchases − cost of sales − stock saved

## Control Accounts
- **Sales ledger (debtors) control:** debit: opening debtors, credit sales, dishonoured cheques, interest charged · credit: cash received, discounts allowed, returns inwards, bad debts, contra (set-offs), closing balance ⚡ Shortcut: the control account looks like one giant debtor account
- **Purchases ledger (creditors) control:** credit: opening creditors, credit purchases · debit: payments, discounts received, returns outwards, contra, closing balance
- **Uses:** check the ledgers' accuracy, find errors quickly, prevent fraud, give totals fast
- **Cash sales and provisions** never go into control accounts

## Incomplete Records and Single Entry
- **Profit from capital:** \( \text{net profit} = \text{closing capital} - \text{opening capital} + \text{drawings} - \text{capital introduced} \) ⚡ Shortcut: capital = assets − liabilities at each date (statement of affairs)
- **Credit sales:** \( \text{cash received from debtors} + \text{closing debtors} - \text{opening debtors} \) (+ discounts allowed, bad debts)
- **Credit purchases:** \( \text{payments to creditors} + \text{closing creditors} - \text{opening creditors} \)
- **Expense for the year:** paid \( + \) closing accrual \( - \) opening accrual \( - \) closing prepayment \( + \) opening prepayment
- **Missing figures:** use mark-up or margin to find sales or cost of sales

## Manufacturing Accounts
- **Prime cost:** \( \text{direct materials} + \text{direct labour} + \text{direct expenses} \) ⚡ Where: direct materials used \( = \) opening stock of raw materials \( + \) purchases \( + \) carriage inwards \( - \) closing stock of raw materials
- **Production cost:** \( \text{prime cost} + \text{factory overheads} + \text{opening work in progress} - \text{closing work in progress} \)
- **Manufacturing profit:** transfer value (market value) − cost of production ⚡ Shortcut: unrealised profit on closing finished goods stock must be provided for
- **Cost classification:** direct (traceable to the product) vs indirect (overheads: factory rent, supervisors' wages, factory power)
- **Cost of goods sold** then goes to the trading account with finished goods stocks

## Accounts of Not-For-Profit-Making Organizations
- **Receipts and payments account:** a summary of the cash book (cash basis, includes capital items)
- **Income and expenditure account:** accruals basis; surplus (income > expenditure) or deficit ⚡ Shortcut: surplus/deficit replaces "profit/loss"; accumulated fund replaces "capital"
- **Subscriptions for the year:** \( \text{received} + \text{closing arrears} - \text{opening arrears} - \text{closing in advance} + \text{opening in advance} \)
- **Accumulated fund:** \( \text{assets} - \text{liabilities} \) at the start
- **Bar / trading activities:** prepare a separate bar trading account; its profit goes to income and expenditure
- **Life membership and entrance fees:** spread over years or capitalised per the club's policy

## Departmental Accounts
- **Separate trading and profit and loss columns** for each department
- **Sharing expenses:** rent and rates by floor area · lighting by floor area or usage · staff costs by number of staff or hours · advertising by sales ⚡ Shortcut: share each expense on the basis that best shows who used it
- **Inter-departmental transfers:** at cost or an agreed price; eliminate unrealised profit on closing stock
- **Decision:** a department with a positive contribution should usually not be closed even if it shows a net loss after shared costs

## Branch Accounts
- **Goods sent to branch at cost or at selling price (invoice price)** · branch stock account, branch debtors account, goods sent to branch account, branch adjustment (mark-up) account
- **Loading:** \( \text{invoice price} - \text{cost} \) ⚡ Shortcut: goods invoiced at cost + 25% → loading \( = \tfrac{25}{125} = \tfrac15 \) of the invoice price
- **Branch profit:** computed in the branch profit and loss account after removing loading
- **Independent branches** keep full books; reconcile current accounts (goods and cash in transit)

## Joint Venture Accounts
- **Memorandum joint venture account:** shows the profit of the whole venture ⚡ Shortcut: profit = sales − all venture expenses of all partners; then share in the agreed ratio
- **Each venturer's books:** a joint venture with (other party) account records their own payments and receipts and their share of profit
- **Settlement:** the party holding more cash pays the balance to the other
- **Joint ventures** are short-term, for one specific project, and end when it is completed

## Partnership Accounts
- **Appropriation account:** net profit + interest on drawings − interest on capital − partners' salaries − (share of residual profit in the profit-sharing ratio) ⚡ Shortcut: interest on drawings is ADDED (partners pay it); interest on capital and salaries are taken OFF
- **Partnership Act 1890 (no agreement):** equal sharing of profits · no interest on capital · no salaries · no interest on drawings · 5% interest on partners' loans
- **Capital accounts:** fixed (change only for new capital) with separate current accounts, or fluctuating
- **Goodwill:** average profit × number of years' purchase, or super-profit method · on admission or retirement, adjust with old and new ratios ⚡ Shortcut: goodwill written off is debited to the new partners in the NEW ratio and credited to the old partners in the OLD ratio
- **Sacrificing ratio:** old share − new share
- **Dissolution:** realisation account (assets at book value vs amounts realised); Garner v Murray for a partner's deficiency (shared in the ratio of last agreed capitals)

## Introduction to Company Accounts
- **Share capital:** authorised (maximum allowed) · issued · called-up · paid-up · uncalled ⚡ Shortcut: calls in arrear = called-up but not yet paid
- **Shares:** ordinary (variable dividend, votes, bear most risk) · preference (fixed dividend, paid before ordinary) · issue at a premium → share premium account (a capital reserve)
- **Debentures:** loans with fixed interest; interest is an expense (charged before profit); dividends are appropriations of profit
- **Reserves:** capital reserves (share premium, revaluation) are not distributable; revenue reserves (general reserve, retained earnings) are ⚡ Shortcut: shareholders' funds = share capital + all reserves
- **Ratios:** earnings per share \( = \dfrac{\text{profit after tax and preference dividend}}{\text{number of ordinary shares}} \) · dividend cover \( = \dfrac{\text{profit for ordinary shareholders}}{\text{ordinary dividend}} \) · gearing \( = \dfrac{\text{debt (long-term loans + preference)}}{\text{capital employed}} \)
- **Dividend:** \( \text{rate} \times \text{nominal value of paid-up shares} \) ⚡ Shortcut: a 10% dividend on ₦1 shares is 10 kobo per share, whatever the market price

## Public Sector Accounting
- **Funds:** Consolidated Revenue Fund (main government account) · Development Fund (capital projects) · Contingencies Fund (emergencies)
- **Basis:** cash basis (traditional) and accrual basis under IPSAS · budget (appropriation) controls spending
- **Officers:** Accountant-General (accounts and treasury) · Auditor-General (audits, reports to the legislature) · accounting officers (permanent secretaries) ⚡ Shortcut: the Accountant-General keeps the accounts; the Auditor-General checks them
- **Documents:** warrants (authority to spend: general, supplementary, reserved), vouchers, Financial Regulations
- **Sources of revenue:** taxes, fees, fines, grants, oil revenue, loans

## Information Technology in Accounting
- **Computerised accounting:** speed, accuracy, storage, easy retrieval · problems: cost, virus, data loss, need for trained staff
- **Hardware and software:** input, processing, output, storage · accounting packages (e.g. Peachtree/Sage, QuickBooks, Tally), spreadsheets ⚡ Shortcut: spreadsheets suit small businesses; integrated packages link all ledgers automatically
- **Controls:** passwords, back-up copies, audit trails, access levels
- **Data terms:** a file is a group of records, a record is a group of fields
"""
