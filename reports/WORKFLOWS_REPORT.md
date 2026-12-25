# Batch E — End-to-End Workflows & Business Rules (v24)

## Flows completed

1. **Admission → enrollment** (existed, verified): approving an application
   creates the student, guardian and profile rows and flips the application
   status — all in one transaction with `FOR UPDATE`, so a double-click
   cannot enroll twice.
2. **Fee payment → accounting**: recording a fee payment now posts a balanced
   journal entry automatically — debit cash (1000) or bank (1010) depending
   on the payment method, credit school fee income (4000). The hook
   (`post_auto`) never raises: if the chart of accounts is empty or the
   database hiccups, the payment itself still succeeds and the ledger skips
   that entry rather than breaking collections.
3. **Procurement → inventory → accounting**: goods received adds stock and
   posts the payable in the same transaction (batch A).
4. **Store sale → stock → accounting**: checkout validates stock under row
   locks; marking paid posts store income; delivering deducts stock
   (batches A/E).
5. **Canteen top-up → POS charge**: meal account debits refuse to go
   negative; every movement is journaled in `meal_transactions` (batch B).

## Business rules applied throughout

* **Transactions**: every multi-row money mutation runs in `db.tx()`; race
  windows use `SELECT ... FOR UPDATE`.
* **Duplicate protection**: status checks before each state transition
  (e.g. "only a new order can be marked paid", "only an ordered request can
  be received"), plus `FOR UPDATE` re-reads inside the transaction, plus the
  CSRF + audit layer every POST already goes through.
* **Audit**: all new actions call `audit()` — they appear in the file log and
  the `audit_log` table like every other action.
* **Permissions**: destructive actions (approve/receive/refund/discount/
  account editing/check-in) are admin-only; finance and management roles get
  the read/working pages via the seeded role pages (see upgrade notes).
* **Multi-campus**: the new modules store plain rows like the rest of the
  system and inherit the existing campus-scoping helpers where present; no
  new hard-coded campus logic was added.

## Known gaps (not simulated)

* Payroll runs (payslip generation from structures/allowances/deductions)
  and tax rules remain manual entries in the existing Payroll module.
* Asset depreciation schedules and bank reconciliation are future work.
