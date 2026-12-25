# Fix report (v25)

## Menus
44 main menus, 658 submenus, 15 major groups. Every submenu target is a registered page.
"Mobile Application & Digital Services" and "My Account" are now placed in a major group explicitly.
Student, receipt and report-card menu links opened "not found" without a record ID; they now go to the list page.

## Database
* schema_v25.sql: notifications.attendance_id allows NULL (broadcasts); discipline.created_by added;
  columns and index that MySQL 8 skipped are added again.
* Schema installer: works with MySQL 8 and MariaDB, logs failures instead of hiding them, retries a
  failed file at the next start, and no longer re-applies the old users.role ENUM over newer roles.

## Code
* Broadcast messages: wrong number of values.
* Goods receiving: wrong number of values, missing created_at.
* Portal shop payment: missing created_at.
* Journal and Store pages: crashed when empty.
* New school year: syntax error when moving grades.
* AI Intelligence: subject and budget sections queried columns that do not exist; budgets now compare the same month.
* Low-stock answers in the assistant: wrong table name.
* Exports: attendance today and staff list queried columns that do not exist.
* API fee summary: wrong column and double-counted payments.
* manage.py backup: ignored the database password.

## How this was tested
All 11 test files pass on a SQLite stand-in for MySQL (no MySQL server was available).
NOT verified on a real MySQL/MariaDB server, and no real SMS, email or payment services were called.
Before going live: back up the database, try on a copy, run `python manage.py init-db`, check the log
for "statement failed", then `python manage.py selftest`.
