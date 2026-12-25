# Enterprise Master Menu & Submenu Architecture (v24.1)

## What changed

The navigation was reorganised from 44 flat main menus into **15 top navigation
groups**, exactly as requested. **Nothing was deleted or duplicated**: all 44
spec menus and all **658 submenus** keep their real, registered routes
(`tests/test_menu.py` and `tests/test_phase3.py` both pass; 0 dead links).

Hierarchy now: **Main menu (15 groups) → Menu (44) → Page → Action.**

## The 15 top groups (MENU_TOP_GROUPS in sg/menu_spec.py)

| # | Top group | Contains (existing menus) |
|---|-----------|---------------------------|
| 1 | Dashboard & Command Center | Dashboard, Workflow & Approval Management, Artificial Intelligence, Business Intelligence & Executive Management, Admin |
| 2 | Admissions & Enrollment | Admissions & Enrollment |
| 3 | Student & Parent Management | Student Management, Parent Management, Alumni Management |
| 4 | Academic Management | Academic Management |
| 5 | Timetable & Attendance | Timetable & Scheduling, Attendance Management |
| 6 | Examination & Assessment | Examination & Assessment |
| 7 | Learning Management System | Learning Management System |
| 8 | Library & Research | Library Management, Research & Thesis Management |
| 9 | Finance, Accounting & Payroll | Finance & Student Fees, Accounting Management, Payroll & Human Resources |
| 10 | Procurement, Inventory & Assets | Procurement & Purchasing, Inventory & Stock Management, Asset Management |
| 11 | Campus, Hostel, Transport & Canteen | Transport Management, Hostel & Accommodation, Campus & Facility Management, Canteen & Point of Sale, School Accounting & Commercial Services |
| 12 | Human Resources & Recruitment | Recruitment & Placement |
| 13 | Communication & Student Services | Communication & Notifications, Events & Activities, Student Services & Support, Help & Support |
| 14 | Digital Portals & Integrations | Digital Portals, Integrations & API Management, Website & Content Management |
| 15 | Administration, Security, Reports & Governance | Reports & Analytics, Data Governance & Management, Cybersecurity & Access Control, Backup & Disaster Recovery, System Administration, User & Account Management, Audit & Compliance, Documents & Records Management |

## Implementation

- `sg/menu_spec.py` — new `MENU_TOP_GROUPS` list (15 groups). Every one of the
  42 `MENU_LAYOUT` menus plus the `Admin` menu is assigned; anything not listed
  (e.g. Gate) is preserved automatically, so no page can disappear.
- `sg/web.py` — new `top_menu_groups()` nests `menu_groups()` under the 15
  groups; `render()` now passes the nested nav to the layout. Role-based
  visibility is unchanged: a menu/page only appears if the user's role may open
  it (`can_open`), and empty menus are dropped.
- `templates/layout.html` — sidebar renders two collapsible levels
  (`details.more.grp` → `details.more.sub` → page links). The page currently
  open auto-expands its submenu and highlights the trail. Badge counts now
  roll up to the top group.
- `assets/style.css` — nested group styling incl. mobile scroll region.
- Searchable navigation: the existing "Go to…" datalist still indexes every
  page label across all groups (recently visited / favorites remain available
  via the Quick Access page and browser history).

## Verification

- `tests/test_menu.py` — 44 menus / 658 submenus / no dead links + new checks:
  exactly 15 top groups, nothing lost in nesting, finance group exposes
  `coa/journal/trialbalance`. **ALL PASS.**
- `tests/test_phase3.py`, `test_core`, `test_ai`, `test_academic` — **ALL PASS**
  (smoke/all_pages need a live MySQL and are expected to fail in the sandbox).
- Packaged `school-gate-python-v24.zip` verified after extraction: 100+ pages
  reachable in nav, all 43 menus nested, `healthz` reports `24.0`.

## v24.2 update — MAIN MENU sidebar (dashboard mock)

The navigation now renders as a fixed dark **left sidebar** ("MAIN MENU"),
matching the dashboard mock: 15 group items with icons and chevrons that
expand to their menus and pages (one open at a time, active trail auto-
expanded), a slim top bar with page search, notification bell, account and
sign-out icons, and a hamburger + off-canvas sidebar on mobile. The dashboard
opens with four headline cards (Students / Teachers / Revenue / Attendance)
and a Quick access card; all previous dashboard widgets are kept below.
Short group labels and icons live in `TOP_SHORT` / `TOP_ICON`
(`sg/menu_spec.py`); `render()` passes `short` and `icons` to the layout.
All tests still pass (`test_menu`, `test_phase3`, `test_core`,
`test_academic`, `test_ai`).
