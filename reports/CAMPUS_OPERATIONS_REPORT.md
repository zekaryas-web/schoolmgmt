# Batch B — Campus Operations (v24)

Pages: `sg/views/campus_ops.py` · templates: fleet/accommodation/meal_accounts
· schema: `schema_v24.sql` (vehicle_maintenance, fuel_logs, hostel_beds,
hostel_beds_log, meal_accounts, meal_transactions, routes.capacity/plate/
active).

## Transport — fleet page (`fleet.php`)

Complements the existing Transport page (routes, fees, rider assignment,
transport fee billing), which is untouched:

* Fleet register: route/vehicle name, model, plate, seats, driver + phone,
  live rider count per vehicle.
* Fuel log: litres, cost, date, odometer; month-to-date fuel cost; CSV
  download.
* Maintenance: service type, cost, done date, next-due date (flagged **due**
  when reached).
* GPS tracking is stated openly as not built in — the page records fleet,
  fuel and maintenance instead of faking live tracking.

## Hostel — beds & accommodation (`accommodation.php`)

Complements the existing Hostel rooms module (rooms, blocks, capacity, fee):

* Beds per room with check-in / check-out. Check-in takes an active student,
  locks the bed in a transaction and refuses a bed that was taken in the
  meantime; check-out frees the bed and stamps the date.
* Every movement is written to `hostel_beds_log` and shown as history.
* **Bill hostel fees**: one click adds the room fee as an invoice for every
  current resident of the room (payment collection stays on the Fees page).

## Canteen — meal accounts (`meal_accounts.php`)

Complements the existing Canteen page (menu, orders):

* Per-student prepaid balances. Top-ups record amount + receipt reference;
  POS charge debits the balance inside a transaction and refuses purchases
  that would go negative; cash refund is admin-only.
* Meal plans (Daily / Weekly / Monthly) per student.
* Live totals: number of accounts, total credit held, recent transaction
  list, CSV download.

## Honest limits

* Transport requests & notifications still route through approvals/messages.
* Hostel room inspections and visitor logs stay on the existing pages.
* Meal plans are labels here — automatic recurring charging per plan is not
  implemented (needs a scheduling rule the school must define first).
