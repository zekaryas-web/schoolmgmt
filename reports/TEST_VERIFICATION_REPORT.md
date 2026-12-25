# Test Verification Report (v24 Phase 3)

Run in the delivery sandbox (no MySQL server available).

| Suite | Result |
|---|---|
| tests/test_menu.py | ALL PASS (11 checks OK) |
| tests/test_core.py | ALL PASS (29 checks OK) |
| tests/test_ai.py | ALL PASS (50 checks OK) |
| tests/test_academic.py | ALL PASS (31 checks OK) |
| tests/test_phase3.py | ALL PASS (57 checks OK) |

`tests/smoke.py`, `tests/all_pages.py`, `tests/flows*.py`, `tests/bespoke.py` need a
live MySQL database (they sign in and click through real pages); they fail in the
sandbox exactly as they did at v23 — run them where the schema is imported.

DB-free end-to-end verification of the package: import app, count routes, verify
all 658 submenu targets exist (test_menu) and the 57 phase-3 checks (test_phase3).

`/healthz` in the sandbox returns 503 'degraded' with `database: down` purely
because there is no MySQL here; on a server with the database it returns 200
`{'status':'ok','version':'24.0',...}`.

## Phase 3 check highlights (test_phase3.py, 57 checks)

- Batch A-F pages registered (12 new pages)
- 658 submenus still resolve; no dead links after remapping
- schema_v24 declares all 12 new tables; loader covers v24
- Journal refuses unbalanced entries / both-sides lines; reversal + draft-only delete
- Procurement receive posts payable; store delivery deducts stock; refund rules
- Checkout inside transaction with FOR UPDATE; post_auto never breaks business flow
- Hostel check-in race-safe + history; meal charge refuses low balance
- SLA hours + first-reply stamp; outbox retry capped at 3 attempts
- Payment gateway test is a real HTTP call; exports audited
- Fee payment & store paid auto-post to the ledger; healthz reports 24.0
- 12 templates present
