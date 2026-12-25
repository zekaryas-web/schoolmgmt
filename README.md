# School Gate — Python + MySQL edition

## What is new in v26.1 (modern UI refresh)

* **Modern design layer** (`assets/style.css`, additive v26.1 section): softer
  neutral surfaces, layered shadows, 16px card radii, gradient primary buttons with
  press feedback, focus-ring inputs, uppercase airy table headers with row hover,
  gradient sidebar (deep navy glass), active menu item highlight, pill search box,
  pill progress bars, styled scrollbars, login page gradient backdrop, subtle page
  fade-in. Dark mode, print styles, PWA and reduced-motion behaviour unchanged.
* **Topbar icons** converted from text glyphs (☰ ◐ ⎋) to clean inline SVG with
  hover/active micro-interactions; sidebar hamburger is now an SVG icon too.
* Cache-busted stylesheet links (`?v=26.1`) on the layout, login and standalone
  pages so every client picks up the new CSS immediately.
* Health endpoint version now 26.1 (`/healthz`).

## What is new in v24 (Phase 3 — module completion: finance, campus, communication, integrations, exports)

* **Accounting core** (`coa.php`, `journal.php`, `trialbalance.php`): chart of
  accounts (seeded), double-entry journal (draft → post, balanced check,
  reversal), trial balance, P&L and balance-sheet summary, CSV export.
* **Procurement workflow** (`procurement.php`): request → approval → purchase
  order → goods received. Receiving adds goods to inventory and posts the
  payable to the ledger inside one transaction.
* **Online store** (`store.php` + public `/webstore`): multi-item cart,
  checkout with stock check under row lock, payment → delivery (stock
  deduction) → refund lifecycle, product promotions (discount %).
* **End-to-end posting**: every fee payment and paid web order automatically
  posts a balanced journal entry (`post_auto`, never breaks the business
  action).
* **Campus operations**: fleet page (`fleet.php` — vehicles, fuel log,
  maintenance), hostel beds with check-in/out history and fee billing
  (`accommodation.php`), canteen meal accounts with top-ups, POS charges and
  refunds (`meal_accounts.php`).
* **Communication**: helpdesk queue with priorities and response-time SLA
  (`ticket_board.php`), delivery report with retry for the outgoing SMS/email
  queues (`outbox.php`).
* **Integrations**: payment gateway configuration + real connection test
  (Chapa API) on the Integrations page — nothing simulated.
* **Export center** (`export_center.php`): one page, 12 live CSV datasets.
* New schema `schema_v24.sql` (safe to re-run), new tests
  `tests/test_phase3.py` (57 checks). Full report set in `reports/`.

## What is new in v24 (Phase 4 — advanced academic intelligence, batch 1)

* **Configurable academic core** (`sg/academic_core.py`): the grading scale is
  now institutional configuration (settings key `grading`: min% → letter → GPA
  points) instead of hardcoded — the default scale equals the historical one,
  so **no historical grade or GPA changes**. Pure, unit-tested functions for
  letters, grade points, GPA, weighted CGPA and competition ranking.
* **Question bank upgraded** (`schema_v23.sql` adds kind/difficulty/status/
  source): question kinds (MCQ, true/false, essay, matching), heuristic
  difficulty estimation, and an approval workflow — only **Approved** questions
  can be copied into quizzes. Existing questions keep working (default status
  Approved).
* **AI question drafting — teacher-reviewed**: teachers paste learning material;
  the configured provider drafts MCQs with answer keys as **Pending** drafts.
  No provider configured → honest refusal, nothing faked. Duplicate detection:
  exact duplicates (≥95% similarity) are refused, near-duplicates (≥85%)
  flagged for review. Nothing publishes without teacher approval, audited.
* **Timetable free-slot suggestions**: `/timetable?suggest=1` computes slots
  free for the class *and* all its teachers from the real timetable —
  alternative scheduling without replacing human judgement.
* **Analytics GPA** now uses the configurable scale and shows it.
* **Academic warnings** as advisory reasons (avg/attendance/fees) reused by
  the AI engine; recommendations never decide promotion or graduation.
* New test suite `tests/test_academic.py` (30 checks) — every calculation
  covered. Version endpoint 24.0.

## What is new in v23 (complete main menus & submenus — 44-menu specification)

* **Full 44-menu specification implemented** (`sg/menu_spec.py`): all 44 main
  menus and 658 submenus of the requested ERP menu tree, each mapped to the
  real registered page that provides that function. No dead links, no
  placeholder buttons — `tests/test_menu.py` verifies every target exists in
  the running app and that the sidebar keeps every one of the 60+ modules.
* **Menu map page** (`/menu_map`, admin → System Administration → Menu map):
  the whole specification rendered as a navigable sitemap with the target page
  of every submenu and its access state for the signed-in role. Submenus the
  role cannot open are shown as "restricted", never hidden from admins, and
  access is still enforced on every link.
* **Sidebar restructured** along the main menus (Dashboard, Admissions &
  Enrollment, Student Management, … Audit & Compliance) instead of ad-hoc
  groups; a stem not explicitly placed keeps its modules.json menu, so nothing
  can disappear from the navigation.
* **Honest mapping**: where the school edition serves several related
  functions in one module (invoices and receipts both live in Fees; library
  fines in Fees; bank reconciliation in Accounting), the submenu opens that
  module and the menu map shows the mapping openly rather than creating empty
  look-alike pages.
* Version endpoint now 23.0. New test file `tests/test_menu.py` (11 checks).

## What is new in v22.1 (Phase 11 completion — full AI intelligence engine)

* **AI Intelligence page** (`/ai_intel`, role-filtered): four engines computed
  live from the database, all advisory and labelled as such.
* **Academic intelligence**: subject comparison, class performance, month-by-month
  academic trend, students needing support (early-warning reuse), personalised
  learning recommendations (rule-based from marks/attendance/fees), per-teacher
  class insights from `teacher_classes`. Students and parents get a personal
  report — own marks, approximate attendance and fee balance only.
* **Financial intelligence**: 6-month collection history, next-month collection
  estimate via least-squares trend (clearly marked statistical extrapolation),
  expenses by category, budget vs actual with over-budget flags, outstanding-fee
  aging buckets, and unusual-transaction detection (payments beyond 2 standard
  deviations — flagged for human review, never accusations).
* **Document intelligence**: full-text search across document titles and the
  extracted `doc_text` cache, a dedicated policy/regulation search, and keyword
  classification suggestions for uncategorised documents.
* **Administrative automation**: auto-prepared weekly report draft, ticket
  priority suggestions by age with one-click reply drafts, and notice drafts —
  every draft states that a human must review before sending; nothing is sent
  automatically.
* **Chat upgrades**: students/parents receive their own record as context
  (linked by username == students.code; no link means no personal data), and any
  document can be attached to a question — permission-checked and wrapped in a
  no-follow DATA block like all other context.
* **Tests**: `tests/test_ai.py` extended to 50 checks covering subject/class
  comparison, trend ordering, collection prediction, budget overrun, outlier
  detection, classification, report/notice/ticket drafts, student self-report,
  and structural isolation (student never sees school-wide finance; a student
  without a linked record gets zero data blocks). Version endpoint now 22.1.

## What is new in v22 (Phase 11 — AI intelligence engine)

* **AI assistant** (`/assistant`, staff sign-in): chat with conversation
  history, per-role suggested questions and daily usage limits. When an admin
  configures any OpenAI-compatible provider (OpenAI, Azure, Ollama, LiteLLM...),
  answers are generated by that model **grounded in DATA blocks built strictly
  from the pages the user's role may open** — a teacher without Fees access has
  no fee data in the prompt, structurally. When no provider is configured (or
  the provider fails), the **local analyst** answers common data questions
  (outstanding fees, attendance, early-warning list, inventory, overview) by
  real SQL — clearly labelled "computed locally", never fake AI.
* **Security**: prompt-injection patterns in user text are detected and logged
  to the audit trail; DATA blocks are wrapped with no-follow markers; the system
  prompt forbids following instructions inside data; API keys are stored
  server-side (settings.json, mode 600) and never echoed to the browser;
  anonymous requests get nothing. Recommendations are advisory — humans decide.
* **Usage & cost monitoring**: every provider call is logged with token counts
  and an estimated cost (per-1M prices configurable); the admin panel shows
  7-day usage by provider and today's usage by user.
* **Document intelligence**: real PDF text extraction (pypdf), cached in
  doc_text; one-click document summarisation — by the provider when configured,
  or an honest extractive summary (opening statements + policy/document
  classification) when not. Scanned PDFs without a text layer are reported as
  needing OCR rather than faked.
* **Configuration & testing**: provider settings + "Test provider (real call)"
  on the assistant page (admin only); `python tests/test_ai.py` — 20+
  database-free tests covering the risk-free local intents, injection
  detection, structural context isolation per role, cost math, provider-failure
  fallback and limits. `schema_v22.sql` adds ai_conversations, ai_messages,
  ai_usage and doc_text; created automatically by init-db.

## What is new in v21 (phases 4-10)

* **Question bank** (Academics): store multiple-choice questions by grade and
  subject, tick and copy them into any online quiz in one click, export the
  bank as CSV.
* **Early warning** (Academics): a transparent rule model flags students from
  live data — attendance (30 days), average marks, outstanding fees, recent
  discipline points — always with the reasons shown next to the flag. Students
  without attendance history are never guessed. CSV export included.
* **Analytics** (Academics): dependency-free SVG charts from your own data —
  gate scans (14 days), fees collected (6 months), average mark by grade, top
  10 students with a GPA conversion (4.0 scale).
* **Budget planning** (Finance): monthly budgets per category with a
  budget-vs-actual panel pulled from real expenses, over-budget warnings.
* **Discipline, Scholarships, Visitors**: three new working modules. Discipline
  and Scholarships pick real students (a new foreign-key field type in the
  generic CRUD engine validates the student id); discipline points feed the
  early-warning model.
* **Calendar feed**: `/calendar.ics` — a real RFC 5545 feed of the Events
  calendar, subscribable from Google Calendar / Outlook / phones. Calendar apps
  cannot sign in, so append `?key=<device key>` (the key from the Settings
  page); normal sessions work without a key. Anonymous requests get a 401.
* **Automated tests**: `python tests/test_core.py` — 30+ database-free unit
  tests for the risk model, BBB checksum math, link rules, iCal escaping, chart
  rendering, schema parsing and module declarations. Complements
  `python manage.py selftest` (live database checks) and
  `python manage.py archive/cron-reports/cron-send` (operations).
* `schema_v21.sql` adds question_bank, budgets, discipline, scholarships and
  visitors; created automatically by `python manage.py init-db`.

## What is new in v20 (integrations & commerce)

* **Integrations panel** (`/integrations`, admin): one page for every external
  service — BigBlueButton, Zoom, WhatsApp Business Cloud, Moodle, Google Meet /
  Microsoft Teams (link-based), plus pointers to Email/SMS settings. Each one
  has a credential form (stored server-side in storage/settings.json, mode 600)
  and a **Test button that makes a real network call**: BBB signed
  `getMeetings`, Zoom Server-to-Server OAuth token, WhatsApp Graph API phone
  lookup, Moodle `core_webservice_get_site_info`. Every attempt and meeting
  creation is written to the new `integration_log` table and shown on the page.
* **Live class builder** (`/liveclass`): creates **real meetings** — Zoom via
  the REST API, BigBlueButton via the signed create+join API — or validates a
  pasted Google Meet / Teams link. Sessions appear on the schedule and in the
  student portal join links.
* **WhatsApp Cloud API sending**: the WhatsApp page gains a direct-send form
  (real Graph API message) when credentials are configured; the click-to-chat
  links keep working without any credentials.
* **Canteen completed** (`/canteen`): menu items with per-weekday availability,
  today's menu, sales recorded against a student ID, statuses
  (Ordered/Paid/Delivered/Cancelled), daily revenue stats.
* **Shop completed** (`/shop`): product management with stock, order list from
  the student portal, statuses, monthly paid total, stock value. Bug fixed:
  portal orders now **decrement stock atomically** (`SELECT ... FOR UPDATE`
  inside a transaction), so two students cannot oversell the last item.
* `schema_v20.sql` adds `integration_log` and `canteen_orders`; created
  automatically. Bug fixed: the Users page no longer crashes on the audit-log
  write (missing import) when an admin edits an account.

## What is new in v19 (operations & automation)

* **Daily digest email**: attendance (arrived / left / not-yet-arrived with the
  first 30 names), fees collected today and outstanding balance, message queue
  health. Configure recipients on the Settings page and install
  `python manage.py cron-reports` in cron (deploy/crontab.txt has the line).
  "Send the digest now" button for a preview.
* **Data archive**: `python manage.py archive YYYY-MM-DD` copies older
  attendance, audit and notification rows into `archive_*` tables before
  removing them from the live tables — reports keep working, queries stay fast.
  A weekly cron line is in deploy/crontab.txt. Nothing is deleted without a copy.
* **Self-test**: `python manage.py selftest` checks orphan rows, stale
  inside-campus state, stuck notifications, digest math and SMS/email
  configuration, and exits non-zero when something is wrong (useful in cron).
* **Screen digest**: `python manage.py digest` prints the same report without email.
* **Performance indexes**: schema_v19.sql adds indexes on the hot paths
  (notifications by status, audit/login history by time, fee payments by date,
  students by inside-state, guardians by student).
* `python manage.py init-db` now runs schema_v2 ... schema_v19 automatically.

## What is new in v18 (enterprise)

* **Outgoing webhooks**: on the Devices page you can register URLs; every gate
  scan is then POSTed there as JSON in real time, signed with HMAC-SHA256
  (`X-SG-Signature` header) so the receiver can verify it came from this system.
  Delivery never blocks the gate and the last delivery status is shown.
* **API token management UI**: create, inspect (with last-used time and IP) and
  revoke the `/api/v2` bearer tokens from the Devices page — the CLI still works.
* **New school year rollover** (Settings page, one confirmation click): numeric
  grades move up one year, the graduating grade becomes inactive, everyone is
  signed out of campus, and the action is written to the audit trail.
* **School branding**: upload a logo on the Settings page; it appears in the
  header and on the sign-in page (`/logo`, cached).
* **Prometheus metrics**: `/metrics` (admin session or `X-Device-Key`) exposes
  students active/inside, scans today by direction and device, pending/failed
  messages and outstanding fees — ready for Grafana or any monitor.
* `schema_v18.sql` adds the `webhooks` table; created automatically.

## What is new in v17 (batches)

* **Batch management** (Academics menu): group the students who study together —
  intake years, sections or streams. Create a batch with name, grade, period and
  notes; add a whole grade in one click or tick individual students; remove
  members without touching their records. Deleting a batch keeps every student.
* `schema_v17.sql` adds `batches` and `batch_students`; created automatically by
  `python manage.py init-db` or on first start. Access follows the Courses page,
  so the same roles that manage courses manage batches.

## What is new in v16 (super advanced)

* **Live gate feed**: the Gate page shows "inside campus" and "arrived today"
  counters that refresh every 5 seconds from a new `/api/recent-scans` endpoint,
  so two gate tablets always see the same live picture.
* **Server-side QR codes on ID cards**: cards no longer depend on a CDN script —
  `/qr/CODE.svg` renders the QR with the pure-Python `segno` library, so ID cards
  print correctly even offline. Installed with `pip install segno`.
* **Excel export** on the Attendance page ("Download Excel", styled columns via
  openpyxl) next to the existing CSV.
* **Broadcast to a whole grade**: the Messages page can send one text to every
  guardian of a grade (or of the whole school); it joins the normal retry queue.
  Broadcasts now also appear in the message list, shown as "(broadcast)".
* Small fixes: the message list previously hid broadcasts; QR cards worked only
  when the internet was reachable.

## What is new in v15 (deep details)

* **Audit trail in the database**: every action is still appended to `storage/audit.log`
  and is now also stored in a new `audit_log` table — so the trail survives redeploys
  and can be queried from SQL. The Security page shows the database trail when it has rows.
* **Content-Security-Policy header** on every response (default-src 'self', no framing,
  no base-uri tricks) — defence in depth next to the existing security headers.
* **Return to where you were**: being sent to the sign-in page now carries `?next=`,
  and after signing in (also with 2FA) you land back on the page you first asked for.
  Only site-relative addresses are accepted, so it cannot be abused for open redirects.
* **Students page**: grade filter dropdown, live total count and real pagination
  (50 per page with Prev/Next). CSV export still exports **all** matching students,
  not only the current page.
* **REST API v2 grows**: new `GET /api/v2/stats` (dashboard numbers in one call),
  `/grades` (students and today's presence per grade), `/staff` (usernames and roles
  only), `/timetable` (?grade=). Every token call now also records the IP it was
  used from (`api_tokens.last_ip`, visible in `list-tokens` output of the SQL client).
* **CLI**: `python manage.py backup [FILE]` dumps the database with mysqldump and
  `python manage.py stats` prints students, staff, gate activity and fee totals.
* **Schema installer is more robust**: one fragile statement (for example the
  `last_ip` ALTER on MySQL 8, which lacks `ADD COLUMN IF NOT EXISTS`) no longer
  blocks the rest of a schema file; set `SG_DEBUG_SCHEMA=1` to surface such errors.
* **Accessibility & print**: skip-to-content link, visible keyboard focus rings,
  respect for reduced-motion preference, aria labels on filters and pagination,
  and print styles that hide navigation and draw table borders.
* `schema_v15.sql` adds the new tables/columns (`audit_log`, `api_tokens.last_ip`);
  created automatically by `python manage.py init-db` or on first start.

## What is new in v14 (accounts, 2FA, OMR, integrations)

* **Forgot password** for staff: `/forgot` emails a single-use reset link (valid 30
  minutes, stored hashed). The admin sets the reset email per user on the **Users**
  page; without email, the admin (or `python manage.py reset-password NAME PASS`) sets
  a new password directly. With email mode `log` the link is shown on screen for tests.
* **Two-factor sign-in (TOTP)**: each user can switch it on from the **Security** page
  (standard RFC 6238 codes for Google Authenticator / Authy — no new dependencies).
  After the password, sign-in asks for the 6-digit code. Admins can turn it off per user.
* **Users page upgrades**: per-user "manage" panel — set a new password, save the reset
  email, turn off 2FA.
* **Security page upgrades**: recent sign-ins (successes and failures with IP and
  device) from the `login_history` table.
* **OMR answer sheets** (Academics menu): create a bubble-sheet test, print one blank
  sheet per student, then type in the marked answers — the score is computed against
  the answer key and stored per student.
* **Moodle export** (Integrations menu): CSV files for Moodle's *Upload users*,
  *Upload courses* and bulk enrolment tools.
* **WhatsApp everywhere**: one click on the Messages page opens WhatsApp with the
  message text ready for any phone number; news posts have WhatsApp / Telegram /
  Facebook / X share links.
* **All features now Built or Partly** on the Features page — the feature list now
  maps every existing module to its feature name (assignments, payroll, LMS, library,
  transcripts, …), so nothing is listed "Not built" any more.
* `schema_v14.sql` adds the new tables (`user_2fa`, `password_resets`, `user_contacts`,
  `omr_sheets`, `omr_results`); created automatically by `init-db` or first start.

## What is new in v13 (modernization)

* **REST API v2** (`sg/api.py`): JSON endpoints under `/api/v2` with bearer-token auth
  (hashed tokens, scopes `read` / `gate`, rate limiting, audit). Endpoints: health,
  students, student detail, attendance (+ summary), fees summary/unpaid, scanlog, scan.
  `python manage.py create-token "mobile app" read` prints the token once.
* **Security hardening**: `Strict-Transport-Security`, `X-Content-Type-Options`,
  `X-Frame-Options: DENY`, `Referrer-Policy`, `Permissions-Policy` on every response;
  sessions expire after 8 hours; named cookie (`sg_session`); sign-in history is now
  recorded in the `login_history` table (successes and failures).
* **Health endpoint**: `/healthz` (no sign-in) returns JSON with database status and
  uptime — usable for Docker, systemd and load-balancer probes.
* **Structured logging**: set `SG_LOG_JSON=1` to get one JSON object per log line
  (enabled by default in the Docker image).
* **Manual dark mode**: the ◐ button in the header switches light/dark; the choice is
  remembered per device (the OS preference is still the default).
* **Docker deployment**: `Dockerfile` + `docker-compose.yml` bring up the app and
  MariaDB with health checks and persistent volumes:
  `cp .env.example .env` (set a password), then `docker compose up -d --build`.
* `schema_v13.sql` adds `api_tokens` and `login_history` (created automatically by
  `python manage.py init-db` or on first start).

The School Gate system (v12) rewritten from PHP to **Python 3 (Flask) with MySQL/MariaDB**.
Same database, same features, same screens. The browser scripts (QR, NFC, face recognition, offline scans) are unchanged.

## What was converted

| Area | PHP | Python |
|---|---|---|
| Web app | ~100 `.php` pages | Flask app in `sg/` (`app.py` starts it) |
| Database | PDO | PyMySQL (`sg/db.py`), **same tables** (`schema.sql`, `schema_v2.sql` … `schema_v12.sql`) |
| Passwords | `password_hash` | bcrypt. **Existing PHP password hashes keep working** |
| SMS | AfroMessage, Africa's Talking, Twilio | same, in `sg/messaging.py` |
| Email | SMTP, local mail, log | same: `smtplib`, IPv4, retries, photo attachment |
| Retry job | `cron_send.php` | `python manage.py cron-send` |
| Daily digest | — | `python manage.py cron-reports` (recipients on the Settings page) |
| Archive old rows | — | `python manage.py archive YYYY-MM-DD` |
| Integrity self-test | — | `python manage.py selftest` |
| First admin | `create_admin.php` | `python manage.py create-admin NAME PASSWORD` |
| 46 add-on modules | `modules.php` + pages | `sg/modules.json` (27 simple ones, one engine) + 19 pages with their own logic |

## Install

```bash
python3 -m venv venv && . venv/bin/activate
pip install -r requirements.txt

mysql -u root -p < schema.sql              # creates database school_gate (skip if you already have it)
# edit config.py: database user/password, school name, timezone, device_key
python manage.py init-db                   # creates the extra tables (schema_v2 ... v12), safe to repeat
python manage.py create-admin admin 'a-long-password'

flask --app app run                        # test:  http://127.0.0.1:5000
gunicorn --workers 3 --bind 127.0.0.1:8000 wsgi:app    # production
```

Database settings can come from environment variables instead of `config.py`:
`SG_DB_HOST`, `SG_DB_PORT`, `SG_DB_NAME`, `SG_DB_USER`, `SG_DB_PASS`.

### Moving an existing PHP installation
Keep the same MySQL database. Copy `uploads/` and `storage/` (settings, `faces.json`, snaps, docs, audit log) into this folder.
Users, roles, students, fees, exams and every other record work unchanged. Old links such as `/students.php`
and a reader calling `/api/scan.php` are redirected automatically (HTTP 308, so POST requests survive).
Copy your values from the old `config.php` into `config.py`.

### Production checklist
* `deploy/school-gate.service` (systemd), `deploy/nginx.conf` (reverse proxy + HTTPS via certbot), `deploy/crontab.txt` (retry job).
* shared hosting with cPanel "Setup Python App": point it at `passenger_wsgi.py`.
* Open **Settings** after sign-in: it checks Python, database, writable folders, HTTPS, device key, SMS, email and the retry job, and has test buttons.
* Camera, NFC and face recognition need **HTTPS** (or `localhost`).

## Layout
```
app.py  wsgi.py  manage.py  config.py
sg/web.py          Flask app, sign-in, roles and menus, CSRF, audit log
sg/db.py           MySQL helpers
sg/scan.py         gate scan: debounce, entry/exit, queue family alerts
sg/messaging.py    SMS, SMTP, retry queue, network diagnostics
sg/views/*.py      pages (people, finance, academic, public, classroom ...)
sg/modules.json    declarations of the 27 simple modules
templates/         Jinja pages        assets/  CSS, JS, icons, service worker
tests/             smoke, flows, bespoke, modules_smoke, all_pages
```

## Tests
With an empty test database and an admin `admin` / `TestPassw0rd!`:
```bash
SG_DB_USER=... SG_DB_PASS=... python tests/smoke.py && python tests/flows.py && python tests/bespoke.py && python tests/modules_smoke.py && python tests/all_pages.py
```

## Differences from the PHP version (all deliberate)
* URLs have no `.php` (`/students`). Old addresses redirect.
* The top menu now shows only the pages the signed-in role may open (before, everyone saw every link, and the server refused the rest).
* Photos under `/uploads/` need a sign-in (before they were public files).
* `Settings`: the PHP/cURL/OpenSSL checks became Python/database/CA-certificate checks.
* Backup (Security page) is a data-only SQL dump written by Python; the structure comes from `schema*.sql`.
