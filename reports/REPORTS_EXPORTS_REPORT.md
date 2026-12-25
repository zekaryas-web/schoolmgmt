# Batch F — Reports & Exports (v24)

## Export center (`export_center.php`)

One page gathering 12 live CSV datasets, generated on request and audited:

| Dataset | Source |
|---|---|
| Students | students |
| Attendance today | attendance (today only) |
| Fee balances | invoices vs payments per active student |
| Payments this month | fee_payments |
| Staff list | users (username, role, last login) |
| Inventory | inventory_items |
| Procurement requests | purchase_requests |
| Store orders | store_orders |
| Meal accounts | meal_accounts |
| Helpdesk tickets | tickets (with priority) |
| Hostel occupancy | hostel_beds × rooms × students |
| Transport riders | route_students × routes × students |

* Downloads are role-safe: the page itself follows the normal role-page
  permission model, and the queries are the same aggregates the pages show.
* Exports open directly in Excel (UTF-8 BOM, formula-injection-safe cells via
  the existing `csv_cell` helper).
* The page links onward to the formatted Reports page (term results, fee
  statements, attendance summaries), the trial-balance CSV, and the student
  import page.

## Honest limits

* PDF generation remains print-friendly HTML (the browser prints it); no
  bundled PDF engine was added to keep the deployment light.
* Scheduled/recurring reports are still manual — the Reports page explains
  what exists; nothing pretends to email a report nightly.
