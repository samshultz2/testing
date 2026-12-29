"""Ready-made Accounting (Principles of Accounts) notes, by the coded JAMB
syllabus's topics (data/jamb_syllabi/principles_of_accounts.json). Each topic's
notes are written in the acc_*.py modules (N = {topic: body}), checked against
the question bank's real past questions."""
from utils.ready_notes import acc_basics, acc_books, acc_final, acc_records, acc_special, acc_firms, acc_public
from utils.ready_notes.compose import compose

VERSION = '2'

_PARTS = {}
for _m in (acc_basics, acc_books, acc_final, acc_records, acc_special, acc_firms, acc_public):
    _PARTS.update(_m.N)

_TOPICS = [
    'Nature and Significance of Book Keeping and Accounting', 'Principles of Double Entry',
    'Ethics, Professional and Regulatory Bodies in Accounting', 'Cash Book',
    'Bank Transactions and Reconciliation Statements', 'Final Accounts of a Sole Trader/Proprietor',
    'Stock Valuation', 'Control Accounts', 'Incomplete Records and Single Entry', 'Manufacturing Accounts',
    'Accounts of Not-For-Profit-Making Organizations', 'Departmental Accounts', 'Branch Accounts',
    'Joint Venture Accounts', 'Partnership Accounts', 'Introduction to Company Accounts',
    'Public Sector Accounting', 'Information Technology in Accounting']

PLAN = {t: [t] for t in _TOPICS}

# memory lines (mnemonics, phrases) at the end of the section they help recall,
# then real past questions worked step by step (in the notes) and answered in
# seconds (in Shortcuts), from the question bank
from utils.ready_notes import acc_mn as _mn, acc_pq as _pq  # noqa: E402
from utils.ready_notes.compose import add_facts as _add_mn, add_past_questions as _add_pq, shortcuts_with as _with  # noqa: E402
from utils.topic_notes import TRICKS as _TRICKS  # noqa: E402
for _part, _adds in _mn.MN.items():
    _PARTS[_part] = _add_mn(_PARTS[_part], _adds, _TRICKS)
_add_pq(_PARTS, _pq.PQ, _TRICKS)
SHORTCUTS = _with({}, _pq.FAST, _pq.NEW)

# key words that send a bank topic name to one of the topics above (the
# longest key word found as whole words wins)
KEYWORDS = {
    'Nature and Significance of Book Keeping and Accounting': [
        'nature and significance of book keeping and accounting', 'nature of accounting',
        'nature and principles of accounting', 'nature & principles of accounting', 'principles of accounting',
        'book keeping', 'bookkeeping', 'accounting concepts', 'accounting conventions', 'concepts and conventions',
        'history of accounting', 'development of accounting', 'users of accounting information',
        'accounting information', 'capital and revenue expenditure'],
    'Principles of Double Entry': [
        'principles of double entry', 'double entry', 'books of account', 'books of original entry',
        'subsidiary books', 'source documents', 'ledger', 'ledgers', 'journal', 'journals', 'trial balance',
        'correction of errors', 'errors', 'suspense account', 'accounting equation', 'corrections'],
    'Ethics, Professional and Regulatory Bodies in Accounting': [
        'ethics, professional and regulatory bodies in accounting', 'ethics', 'professional bodies',
        'regulatory bodies', 'professional and regulatory bodies', 'accounting bodies', 'ican', 'anan',
        'accounting standards', 'code of ethics'],
    'Cash Book': ['cash book', 'cashbook', 'cash books', 'petty cash', 'petty cash book', 'imprest',
                  'imprest system', 'three column cash book', 'discounts', 'trade discount', 'cash discount'],
    'Bank Transactions and Reconciliation Statements': [
        'bank transactions and reconciliation statements', 'bank reconciliation', 'bank reconciliation statement',
        'bank reconciliation statements', 'bank transactions', 'reconciliation statements', 'banking'],
    'Final Accounts of a Sole Trader/Proprietor': [
        'final accounts of a sole trader', 'final accounts of a sole trader/proprietor', 'final accounts',
        'sole trader', 'sole proprietor', 'trading account', 'profit and loss account', 'balance sheet',
        'trading, profit and loss account', 'adjustments', 'depreciation', 'provision for doubtful debts',
        'bad debts', 'accruals and prepayments', 'year end adjustments'],
    'Stock Valuation': ['stock valuation', 'inventory valuation', 'valuation of stock', 'stock', 'inventory',
                        'fifo', 'lifo', 'stock control'],
    'Control Accounts': ['control accounts', 'control account', 'sales ledger control account',
                         'purchases ledger control account', 'total accounts', 'self balancing ledgers'],
    'Incomplete Records and Single Entry': ['incomplete records and single entry', 'incomplete records',
                                            'single entry', 'statement of affairs'],
    'Manufacturing Accounts': ['manufacturing accounts', 'manufacturing account', 'manufacturing',
                               'cost of production', 'prime cost', 'costing', 'cost accounting'],
    'Accounts of Not-For-Profit-Making Organizations': [
        'accounts of not-for-profit-making organizations', 'not-for-profit-making organizations',
        'not for profit making organizations', 'not for profit', 'non-profit making organisations',
        'non profit making organizations', 'non profit', 'clubs and societies', 'clubs', 'receipts and payments',
        'income and expenditure', 'accumulated fund'],
    'Departmental Accounts': ['departmental accounts', 'departmental account', 'departmental'],
    'Branch Accounts': ['branch accounts', 'branch account', 'branches', 'branch'],
    'Joint Venture Accounts': ['joint venture accounts', 'joint venture', 'joint ventures', 'specialised accounts',
                               'specialized accounts', 'consignment', 'consignment accounts'],
    'Partnership Accounts': ['partnership accounts', 'partnership', 'partnerships', 'partnership account',
                             'goodwill', 'admission of a partner', 'dissolution of partnership', 'dissolution'],
    'Introduction to Company Accounts': [
        'introduction to company accounts', 'company accounts', 'company', 'companies',
        'limited liability companies', 'limited companies', 'share capital', 'shares', 'debentures',
        'issue of shares', 'interpretation of accounts', 'interpretation', 'accounting ratios', 'ratios',
        'ratio analysis'],
    'Public Sector Accounting': ['public sector accounting', 'public sector', 'government accounting',
                                'interpretation & public sector', 'public finance', 'government accounts'],
    'Information Technology in Accounting': ['information technology in accounting', 'information technology',
                                             'computers in accounting', 'computerised accounting',
                                             'computerized accounting', 'ict', 'ict in accounting'],
}


def topics():
    from utils.topic_notes import TRICKS
    out = {}
    for name, parts in PLAN.items():
        if all(p in _PARTS for p in parts):
            out[name] = compose([(p, _PARTS[p]) for p in parts], TRICKS)
    return out
