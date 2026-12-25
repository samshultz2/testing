"""Accounting notes, part 2: cash book and bank reconciliation.
N = {topic: body}."""

N = {}

N['Cash Book'] = r"""
## What the cash book is
- The cash book records all **cash and bank receipts (debit side)** and **payments (credit side)**. It is **both a book of original entry and a ledger account** (it has the features of a day book and a ledger).
- **Debit side**: cash sales, cash receipts from debtors, capital brought in, discounts allowed. **Credit side**: cash purchases, payments to creditors and expenses, drawings, discounts received.
- Opening balance + receipts − payments = closing balance. Example: opening ₦15,200, receipts ₦36,000, closing ₦18,400 → payments = 15,200 + 36,000 − 18,400 = **₦32,800**. Opening ₦12,202, receipts ₦40,000, closing ₦15,300 → payments **₦36,902**.

## Types of cash book
- **Single-column** — cash only; suits a **petty trader where there is no bank**.
- **Two-column** — cash and bank columns.
- **Three-column** — cash, bank and **discount** columns; its use is determined by **cash discounts**. Cash receipts and payments involving discounts are entered here.
- **Petty cash book** — small expenses, with **analysis columns**; it records on **both sides** (receipts of the float and payments).

## Contra entries
- A **contra entry** is a transaction recorded on **both sides of the cash book** (cash and bank columns): withdrawing cash from the bank for office use (debit cash, credit bank) or paying cash into the bank (debit bank, credit cash — **cash falls, bank rises**). It completes its double entry **within the cash book**; it is marked "C".

## Discounts
- **Trade discount** — a reduction from the catalogue (list) price given by a wholesaler to a retailer; **not recorded** in the books.
- **Cash discount** — given to **encourage prompt payment** within a period; it **is recorded**.
- **Discount allowed** — given **to customers (debtors)**; shown in the **debit (left)** discount column; an **expense** — entry: **debit discount allowed, credit the debtor**.
- **Discount received** — from suppliers; **credit side** column; an **income credited to profit and loss** — entry: **debit the creditor, credit discount received**.
- The discount columns are **not balanced**; they are **memorandum columns**, and their totals are posted periodically: total discount allowed to the **debit of discount allowed account**, total discount received to the **credit of discount received account**. So both appear in the trial balance after posting.
- Worked examples:
  - 10 bags at ₦500 = ₦5,000; 5% trade discount → ₦4,750; 12% cash discount on ₦4,750 = **₦570 discount received**.
  - List price ₦800, 25% trade discount → ₦600; terms 2/10, n/30 paid in 10 days → 2% of 600 = 12 → cash **₦588**.
  - 36 notebooks at ₦10 = ₦360; 5% trade → ₦342; 1% cash → **₦338.58**.
  - Goods ₦9,000 with 5% cash discount paid promptly → **₦8,550**.
  - Abba offers 5% cash discount on ₦10,000 → discount allowed account **debited with ₦500**.

## Other cash book entries
- **Cash sales banked**: debit bank, credit sales.
- A **dishonoured cheque** is entered on the **credit side of the bank column** (and debited back to the customer).
- Buying vans for cash: debit vehicles, the credit is in the **cash book**.

## Petty cash and the imprest system
- The **imprest** (float) is the **fixed amount** given to the petty cashier at the start of a period.
- At the end of the period the petty cashier is **reimbursed exactly what was spent**, restoring the float. Cycle: **float → expenses paid → cash from main cashier/bank → float**.
- Petty cash account is **debited when the fund is set up and every time it is replenished**. The petty cash book is subsidiary to the **cash book**.
- Advantages: **relieves the chief cashier of numerous small payments**, ensures **accountability** for every expense, easy checking, limits fraud, trains junior staff. The imprest amount need not be the same for every organisation.
- Workings: imprest ₦1,380; spent ₦350 + ₦335 + ₦265 = ₦950 → reimbursement **₦950**. Imprest ₦1,250, closing balance ₦235, stationery ₦655 → other payment = 1,250 − 235 − 655 = **₦360**.

## Common traps
- **Three-column cash book exists because of cash discounts.**
- **Contra = between cash and bank columns.**
- **Discount allowed: debit side, expense, debit discount allowed / credit debtor.**
- **Discount received: credit side, income.**
- **Trade discount is never recorded.**
- **Imprest is restored by the amount spent.**

## Quick revision
- Purpose and sides of the cash book.
- Types of cash book.
- Contra entries.
- Trade and cash discounts.
- Petty cash and the imprest system.

=== Easy ways to remember ===
## In one minute
- **Debit = money in; Credit = money out.**
- **Allowed is on the left, Received is on the right.**
- **Imprest refill = amount spent.**

=== Step: Sides and types ===
## In and out 🧠 "In on the left, out on the right"
- Receipts go on the debit side and payments on the credit side.
- Opening balance plus receipts less closing balance gives payments.
- Single column is cash only; two column adds bank; three column adds discount.
- A contra entry moves money between cash and bank inside the cash book.

=== Step: Discounts ===
## Two kinds 🧠 "Trade is hidden, cash is written"
- Trade discount is a cut in the list price and is not recorded.
- Cash discount rewards quick payment and is recorded.
- Discount allowed to customers is an expense on the debit side.
- Discount received from suppliers is an income on the credit side; work trade discount first, then cash discount.

=== Step: Imprest ===
## Petty cash 🧠 "Spend it, claim it, refill it"
- The imprest is a fixed float given to the petty cashier.
- At period end the cashier gets back exactly what was spent.
- The petty cash account is debited when set up and each time refilled.
- It relieves the chief cashier of many small payments and gives control.

## Quick summary
- Cash book sides and types.
- Discounts.
- Petty cash imprest.
"""

N['Bank Transactions and Reconciliation Statements'] = r"""
## Bank accounts and documents
- A **current account** is used for cheques; **commission on turnover** is charged on **current accounts only**. Savings and fixed deposit accounts earn interest.
- **Pay-in (paying-in) slip** — used to make **lodgements (deposits)** into an account; the source document for cash paid into the bank.
- **Cheque** — an order to a bank to pay; the **drawer** writes it, the **payee** is the person named to receive it, the **drawee** is the bank. The **cheque stub (counterfoil)** shows amounts paid out.
- **Bank statement** — the bank's copy of the customer's account; with **debit and credit notes** it gives the firm information on its dealings with the bank.
- **Standing order** — an instruction given **by the customer to the bank** to pay a fixed sum regularly. **Direct debit** — the payee draws money from the account by authority.
- **Cheque clearing** — the process of settling cheques between banks. A bill **negotiated to a bank** before maturity is **discounted**. Endorsing a cheque to another person is **cheque transfer**.
- **ATM card** — to draw cash; a **smart card** chip lets the ATM read account details. A transfer cannot be made where the transferor **has insufficient funds**.

## Recording bank transactions
- Paying rent by cheque: **debit rent, credit bank**. Buying a vehicle by cheque: debit motor vehicle (asset increases), credit bank.
- **Cheque issued** by the business: **credit cash book (bank), debit the payee/creditor**.
- **Cheque received** later **dishonoured**: **credit cash book, debit the drawer (customer)**.
- Capital brought in by cheque: **debit bank, credit capital**.
- In the bank's books the customer's deposit is a **credit**; so a **credit balance on the bank statement** means money in the customer's favour, and a debit balance is an **overdraft**. Example: overdraft ₦190,000, a debtor pays in ₦400,000 → balance **₦210,000 in favour**. Credit balance ₦1,500,000 plus deposit ₦1,700,000 → **₦3,200,000 credit**.

## Why cash book and bank statement differ
- **Timing differences**:
  - **Unpresented cheques** — cheques **issued and credited in the cash book** but **not yet presented** to the bank.
  - **Uncredited cheques (lodgements)** — deposits entered in the cash book **not yet credited** by the bank; they make the cash book higher than the statement.
- **Items the bank knows first** (update the cash book): **bank charges**, interest charged, **direct debits and standing orders**, **direct credits (credit transfers)**, **interest received**, dividends collected, **dishonoured cheques**. Items like direct credits and interest received **overstate the bank statement** compared with the cash book.
- **Errors** in the cash book or by the bank.

## Steps in reconciliation
1. **Update the cash book**: add direct credits, interest received and a note collected by the bank; deduct bank charges, standing orders, direct debits, dishonoured cheques. This gives the **adjusted cash book balance**.
2. **Prepare the bank reconciliation statement**: start with the adjusted cash book balance; **add unpresented cheques**; **deduct uncredited cheques** → balance as per bank statement (or the reverse when starting from the statement).
- To make the cash book balance equal to the bank statement it is usual to **add unpresented cheques**. When starting from the cash book balance you **add unpresented cheques and deduct uncredited ones**.
- **Bank errors** (e.g. charging the company for another company's cheque) and outstanding cheques and deposits in transit adjust the **bank statement side**; **bank service charges** and casting errors adjust the **cash book side**.
- With an **overdraft** (credit balance in the cash book) the signs reverse.
- Worked idea: adjusted cash book ₦6,315, unpresented cheques ₦1,000 → statement shows 6,315 + 1,000 = ₦7,315 if no uncredited items.

## Importance of reconciliation
- Detects **errors and fraud**, shows the **true bank balance**, brings the cash book up to date, explains differences and, with incomplete records, checks that **all cash takings are banked**.

## Common traps
- **Standing order: customer instructs the bank.**
- **Unpresented = issued, not yet presented; uncredited = deposited, not yet credited.**
- **Start with cash book: add unpresented, deduct uncredited.**
- **Bank charges and direct credits go into the cash book first.**
- **Cheque issued: credit bank, debit payee.**
- **Pay-in slip records cash paid into the bank.**

## Quick revision
- Bank documents and terms.
- Recording bank transactions.
- Causes of differences.
- Steps in reconciliation.
- Uses of reconciliation.

=== Easy ways to remember ===
## In one minute
- **UP-AD: Unpresented Plus, uncredited deDucted (from cash book).**
- **Bank-first items fix the cash book; timing items go in the statement.**

=== Step: Bank words ===
## Know the papers 🧠 "Slip in, stub out"
- A pay-in slip records money paid into the bank.
- A cheque stub shows money paid out by cheque.
- A standing order is the customer's instruction to the bank.
- Clearing settles cheques between banks; a bill sold to a bank early is discounted.

=== Step: Causes of difference ===
## Why they differ 🧠 "Late, Unknown, Wrong"
- Late items are unpresented cheques and uncredited lodgements.
- Unknown items are bank charges, direct debits, direct credits, interest and dishonoured cheques.
- Wrong items are errors by the firm or the bank.
- Direct credits and interest received make the bank statement higher than the cash book.

=== Step: Reconcile ===
## Two moves 🧠 "Fix the book, explain the rest"
- First update the cash book with the items only the bank knew.
- Then start from the adjusted balance, add unpresented cheques and deduct uncredited ones.
- The result should equal the bank statement balance.
- Bank errors and timing items are adjusted on the statement side.

## Quick summary
- Bank documents.
- Causes of differences.
- Reconciliation steps.
"""
