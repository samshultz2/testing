"""Principles of Accounts: memory lines (mnemonics, catchy phrases, short
sentences) put at the end of the full-notes section they help recall:
{topic: {heading: md}}."""


def _r(*lines):
    return '\n'.join('- 🧠 **Remember:** ' + x for x in lines)


MN = {
    'Nature and Significance of Book Keeping and Accounting': {
        'History and development': _r('"**Pacioli in 1494 Put Pairs In**": Luca Pacioli wrote down double entry in Venice, 1494.'),
        'Objectives and uses': _r('"**Owners, Lenders, Workers, Government, Customers, Suppliers, Public**": all users of accounting information need it to decide.'),
        'Accounting concepts (assumptions)': _r(
            '"**Every Good Dog Makes Happy Pups Alone**": Entity, Going concern, Dual aspect, Money measurement, Historical cost, Periodicity, Accrual.',
            '"**Going concern = Going on**": value assets at cost, not at what a forced sale would fetch.'),
        'Accounting conventions': _r('"**People Can Make One Decision**": Prudence, Consistency, Materiality, Objectivity, Disclosure.',
                                      '"**Prudence: Pessimistic about Profit**": never count a profit early; provide for every known loss.'),
        'Capital and revenue items': _r('"**Capital Creates, Revenue Runs**": capital spending creates or improves a fixed asset; revenue spending runs the business.'),
    },
    'Principles of Double Entry': {
        'The accounting equation': _r('"**A = C + L**": Assets = Capital + Liabilities, always.'),
        'The double entry rule': _r(
            '"**DEAD CLIC**": Debit Expenses, Assets, Drawings; Credit Liabilities, Income, Capital.',
            '"**Debit the receiver, credit the giver.**"'),
        'Source documents': _r('"**I Can Do Really Careful Paperwork, Probably**": Invoice, Credit note, Debit note, Receipt, Cheque stub, Pay-in slip, Petty cash voucher.'),
        'Books of original entry (subsidiary books)': _r('"**Sales day book = credit Sales; cash never enters a day book.**"'),
        'The trial balance': _r('"**CROPCC keeps the totals equal**": errors of Commission, Reversal, Omission, Principle, Compensating, and Copying the original entry wrongly do not show.'),
        'Effect of errors on profit': _r('"**Wrong side = double the damage.**"'),
    },
    'Ethics, Professional and Regulatory Bodies in Accounting': {
        'Professional accounting bodies in Nigeria': _r('"**ICAN came in Sixty-five; ANAN in Ninety-three.**"'),
        'Code of ethics for accountants': _r('"**I Owe People Clear Books**": Integrity, Objectivity, Professional competence, Confidentiality, Behaviour (professional).'),
        'Accounting standards — why they matter': _r('"**IASB Issues IFRS**": the international board writes the international standards; the FRC enforces them in Nigeria.'),
    },
    'Cash Book': {
        'Types of cash book': _r('"**One column cash, two adds bank, three adds discount.**"'),
        'Contra entries': _r('"**C for Contra, C for Cash-to-bank.**"'),
        'Discounts': _r(
            '"**Allowed = Away (to customers), an expense; Received = Reward, an income.**"',
            '"**Trade discount Takes no entry.**"'),
        'Petty cash and the imprest system': _r('"**Imprest top-up = what was spent.**"'),
    },
    'Bank Transactions and Reconciliation Statements': {
        'Why cash book and bank statement differ': _r('"**Timing, Bank-first, Errors**": unpresented and uncredited cheques, items the bank knows first (charges, standing orders, direct credits), and errors.'),
        'Steps in reconciliation': _r('"**From the cash book: Plus Unpresented, Minus Uncredited (PUMU).**"'),
    },
    'Final Accounts of a Sole Trader/Proprietor': {
        'Trading account': _r('"**Open, Buy, Carry in, Close**": opening stock + purchases + carriage inwards − closing stock = cost of goods sold.'),
        'Profit and loss account': _r('"**Carriage IN to Trading, carriage OUT to Profit and loss.**"'),
        'Adjustments': _r('"**Accrued = Add (still owed); Prepaid = Peel off (paid ahead).**"'),
        'Depreciation': _r('"**Straight line = Same each year; Reducing balance = Reduces each year.**"'),
        'Balance sheet': _r('"**Fixed first, then current; liquid last**" (the usual order of assets).'),
    },
    'Stock Valuation': {
        'Methods of pricing issues and closing stock': _r('"**FIFO: First In, First Out; LIFO: Last In, First Out.**"'),
        'Effect of rising and falling prices': _r('"**Rising prices: FIFO Fattens profit; LIFO Lowers tax.**"'),
        'Closing stock from gross profit (missing stock)': _r('"**Cost of goods sold = Sales − Gross profit**", then closing stock = goods available − cost of goods sold.'),
    },
    'Control Accounts': {
        'Sales ledger control account': _r('"**Debtors Debit: Due, Dishonoured; Debtors Credit: Cash, Discount, Returns, Bad debts.**"'),
        'Purchases ledger control account': _r('"**Creditors are a mirror: Pay, Discount received, Returns out on the left.**"'),
        'Contra (set-off)': _r('"**Contra cuts both**": it reduces the debtors and the creditors control accounts by the same amount.'),
    },
    'Incomplete Records and Single Entry': {
        'Statement of affairs': _r('"**Capital = Assets − Liabilities (CAL).**"'),
        'Profit by comparing capitals': _r('"**Close − Open + Drawings − New money = Profit.**"'),
        'Mark-up and margin': _r('"**Mark-up on cost, Margin on sales**": a/b mark-up is a/(a+b) margin.'),
    },
    'Manufacturing Accounts': {
        'Elements of cost': _r('"**Prime is Direct; overheads are Indirect.**"'),
        'Layout': _r('"**Materials, Prime, Factory, Goods produced**" (each line adds a layer: wages and royalties, overheads, then work in progress).'),
        'Items that are NOT in the manufacturing account': _r('"**If it is not in the Factory, it is not in the account.**"'),
    },
    'Accounts of Not-For-Profit-Making Organizations': {
        'Receipts and payments account': _r('"**Receipts and payments = Real cash only.**"'),
        'Income and expenditure account': _r('"**I and E is the club\'s P and L: Surplus or Deficit, never Profit.**"'),
        'Accumulated fund': _r('"**Accumulated fund = the club\'s capital.**"'),
        'Subscriptions': _r('"**Arrears are Assets; Advance is Against (a liability).**"'),
    },
    'Departmental Accounts': {
        'Bases of apportionment': _r(
            '"**Space for Rent, Sales for Selling, Staff for Salaries.**"',
            '"**Discount received follows Purchases.**"'),
        'Inter-departmental transfers': _r('"**The Receiver is Debited.**"'),
    },
    'Branch Accounts': {
        'Methods of charging goods to a branch': _r('"**Cost, Cost-plus, or Selling price**": the three ways to invoice a branch.'),
        'Mark-up arithmetic': _r('"**A quarter on cost is a fifth of the price; a half on cost is a third of the price.**"'),
        'Head office accounts (dependent branch)': _r('"**Head office Debits the Branch for goods sent.**"'),
    },
    'Joint Venture Accounts': {
        'Joint venture and partnership compared': _r('"**Venture ends with the job; Partnership goes on.**"'),
        'Steps in a memorandum joint venture account': _r('"**Costs left, Sales right, Balance shared.**"'),
    },
    'Partnership Accounts': {
        'The partnership deed': _r('"**No deed? Equal shares, no Salary, no Interest, Five percent on Loans**" (Partnership Act 1890).'),
        'Final accounts of a partnership': _r('"**Add Drawings interest, Subtract Salaries and Capital interest, Share the rest.**"'),
        'Goodwill': _r('"**Goodwill = Paid − Net assets**" or years\' purchase × average profit.'),
        'Dissolution': _r('"**Assets Into Realisation**": Dr realisation, Cr each asset; then sell, pay debts, share the profit or loss.'),
    },
    'Introduction to Company Accounts': {
        'Share capital terms': _r('"**All Investors Call Payment**": Authorised, Issued, Called-up, Paid-up (each no bigger than the last).'),
        'Types of shares and debentures': _r('"**Preference = Priority; Ordinary = Owner\'s risk; Debenture = Debt.**"'),
        'Issue of shares': _r('"**Above = Premium; Below = Discount; Applicants get Allotment.**"'),
        'Accounting ratios': _r('"**Acid test drops the stock.**"'),
    },
    'Public Sector Accounting': {
        'Budget and appropriation': _r('"**Bill, Act, Warrant**": the budget is a bill, passed into an act, and spending needs a warrant; before the act, a provisional general warrant.'),
        'Officers and control': _r('"**Accountant-General Accounts; Auditor-General Audits.**"'),
        'Revenue and expenditure': _r('"**Capital Comes to stay; Recurrent Recurs.**"'),
    },
    'Information Technology in Accounting': {
        'Software': _r('"**System runs the machine; Application runs the job.**"'),
        'Data processing terms': _r('"**Master is Lasting; Transaction is Today\'s.**"'),
        'Controls in a computerised system': _r('"**Passwords, Back-ups, Audit trails**": keep it Private, Back it up, Trace it.'),
    },
}
