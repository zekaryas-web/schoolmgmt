# Batch A — Finance & Administration (v24)

Pages: `sg/views/finance_admin.py` · templates: coa/journal/trialbalance/
procurement/store/webstore · schema: `schema_v24.sql` (gl_accounts,
journal_entries, journal_lines, purchase_requests, store_orders,
store_order_items, plus `products.discount_pct` / `products.active`).

## Accounting

* **Chart of accounts** (`coa.php`): one-click seed of the standard chart
  (cash, bank, receivables, inventory, fixed assets, payables, salary
  payable, capital, fee/store/canteen/transport/hostel income, salaries,
  supplies, utilities, maintenance, transport costs, other). Codes are
  unique; accounts with journal history are hidden instead of deleted.
* **Journal** (`journal.php`): up to 6 lines per draft entry. Rules enforced:
  at least two lines, never both debit and credit on one line, debits must
  equal credits, accounts must exist and be active. Admin posts drafts; only
  posted entries move balances. Reversal creates an equal-and-opposite posted
  entry and keeps the original. Drafts can be deleted, posted ones cannot
  (unpost first).
* **Trial balance & statements** (`trialbalance.php`): totals of posted lines
  per account; balanced flag; income statement (net profit/loss) and
  balance-sheet summary (assets vs liabilities + equity + retained profit),
  with an honest note about what a difference means. CSV download.

## Procurement

`procurement.php` implements the full chain Requested → Approved → Ordered →
Received (plus Rejected / Cancelled), with generated request numbers
(`PR-YYMM-####`) and purchase-order numbers. Receiving runs in one
transaction (`FOR UPDATE`): goods are added to the matching inventory item
(or a new one created) and a posted journal entry books Inventory (debit)
against Accounts payable (credit) using account codes 1200/2000. CSV export
and status counts included.

## E-commerce

* **Public storefront** `/webstore` (no sign-in): active products with
  discounted prices, session cart, stock check on every add, checkout under
  row locks that re-validates stock and prices and writes
  `store_orders` + `store_order_items`. Payment is recorded by the office
  (cash/bank/mobile/other) — the system does not pretend to collect money.
* **Back office** `store.php`: order lifecycle New → Paid → Delivered (stock
  deducted) → Refunded / Cancelled with strict status rules; promotion
  discount % per product; show/hide on the web store; month-to-date paid
  total; open-order count.
* Paid orders post Store sales income (4010) against cash/bank (1000/1010)
  automatically.

## Honest limits

* Bank reconciliation, per-account statements and period closing are not
  implemented yet (trial balance + journal are the working core).
* Procurement has one approval step; multi-level approval chains belong to
  the workflow engine later.
