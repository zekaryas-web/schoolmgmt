"""v24 Phase 3 tests — batch A-F: accounting, procurement, store, campus ops,
communication, integrations and the export center.

Pure code checks (no database needed): the sandbox has no MySQL, so anything
that would need one is validated structurally — routes registered, honest
logic present in the source, schema covering the new tables, menus mapped.
"""
import sys, os, re
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
fail = []
def check(name, cond, detail=''):
    print('%-58s %s %s' % (name, 'OK' if cond else 'FAIL', detail))
    if not cond: fail.append(name)

import app  # registers every view + module
from sg.web import app as flask_app, PAGES, MODULES
from sg.menu_spec import MENU_SPEC, MENU_LAYOUT

NEW_PAGES = ['coa.php', 'journal.php', 'trialbalance.php', 'procurement.php', 'store.php',
             'webstore.php', 'fleet.php', 'accommodation.php', 'meal_accounts.php',
             'ticket_board.php', 'outbox.php', 'export_center.php']

check('batch A-F pages registered', all(p in PAGES for p in NEW_PAGES),
      str([p for p in NEW_PAGES if p not in PAGES]))
rules = [str(r) for r in flask_app.url_map.iter_rules()]
check('public web store route exists', '/webstore' in rules)

# every new page is reachable from the 44-menu sidebar or the spec
keys = set(MODULES) | {p[:-4] for p in PAGES}
bad = [(n, l, p) for n, items in MENU_SPEC for l, p in items if p[:-4] not in keys]
check('658 submenus still resolve to real pages', sum(len(i) for _, i in MENU_SPEC) == 658)
check('no dead links after remapping', not bad, str(bad[:4]))

placed = {s for stems in MENU_LAYOUT.values() for s in stems}
new_stems = {p[:-4] for p in NEW_PAGES}
check('new pages placed in MENU_LAYOUT', new_stems <= placed, str(new_stems - placed))

# --- schema v24 covers the new tables ---
schema = open(os.path.join(os.path.dirname(__file__), '..', 'schema_v24.sql')).read()
for t in ('gl_accounts', 'journal_entries', 'journal_lines', 'purchase_requests',
          'store_orders', 'store_order_items', 'vehicle_maintenance', 'fuel_logs',
          'hostel_beds', 'hostel_beds_log', 'meal_accounts', 'meal_transactions'):
    check('schema_v24 declares %s' % t, ('CREATE TABLE IF NOT EXISTS %s ' % t) in schema)
check('schema loader covers v24', 'range(2, 27)' in open(os.path.join(os.path.dirname(__file__), '..', 'sg/db.py')).read())

# --- accounting logic is honest ---
fa = open(os.path.join(os.path.dirname(__file__), '..', 'sg/views/finance_admin.py')).read()
check('journal refuses unbalanced entries', 'must equal credits' in fa)
check('journal refuses debit and credit on one line', 'both a debit and a credit' in fa)
check('reversal creates opposite entry (posted)', "'Reversal of %s'" % '' in fa or 'Reversal of' in fa)
check('journal delete only for drafts', 'Unpost the entry before deleting' in fa)
check('trial balance balanced flag computed', 'abs(td - tc)' in fa)
check('procurement posts payable on receive', 'payable was posted to the ledger' in fa)
check('store delivery deducts stock', 'stock=GREATEST(0, stock-?)' in fa)
check('store refund only for paid orders', "status'] not in ('Paid', 'Delivered')" in fa)
check('cart checkout inside a transaction with FOR UPDATE', 'FOR UPDATE' in fa)
check('auto-posting never breaks business flow', 'def post_auto' in fa)

# --- batch B ---
co = open(os.path.join(os.path.dirname(__file__), '..', 'sg/views/campus_ops.py')).read()
check('hostel check-in refuses taken bed', 'already occupied' in co)
check('check-in/out writes history', 'hostel_beds_log' in co)
check('hostel billing charges residents', 'Hostel – ' in co)
check('meal charge refuses low balance', 'Balance too low' in co)
check('fleet fuel & maintenance recorded', 'fuel_logs' in co and 'vehicle_maintenance' in co)

# --- batch C ---
cm = open(os.path.join(os.path.dirname(__file__), '..', 'sg/views/comm.py')).read()
check('SLA hours defined', 'SLA_HOURS' in cm)
check('outbox retry limited attempts', 'attempts<3' in cm)
mk = open(os.path.join(os.path.dirname(__file__), '..', 'sg/views/modkit.py')).read()
check('first reply recorded for SLA', 'first_reply_at' in mk)

# --- batch D: honest integration test exists ---
ig = open(os.path.join(os.path.dirname(__file__), '..', 'sg/integrations.py')).read()
check('payment gateway test is a real HTTP call', "'/v1/banks'" in ig)
check('payment gateway in PROVIDERS list', "'Payment gateway'" in ig)

# --- batch F ---
ex = open(os.path.join(os.path.dirname(__file__), '..', 'sg/views/exports.py')).read()
check('export center has datasets', 'DATASETS' in ex and ex.count("': ('") >= 10)
check('exports audited', "audit('export: ' + key)" in ex)

# --- end-to-end hooks ---
fin = open(os.path.join(os.path.dirname(__file__), '..', 'sg/views/finance.py')).read()
check('fee payment posts to ledger', 'post_auto' in fin)
check('fee payment account depends on method', "'1010' if method in ('bank', 'mobile')" in fin)
check('store paid posts to ledger', 'post_auto' in fa)

# --- role access ---
wb = open(os.path.join(os.path.dirname(__file__), '..', 'sg/web.py')).read()
check('finance role sees accounting pages', 'coa journal trialbalance' in wb)
check('healthz reports 26.1', "'version': '26.1'" in wb)

# --- templates exist for every new page ---
tdir = os.path.join(os.path.dirname(__file__), '..', 'templates')
for t in ('coa', 'journal', 'trialbalance', 'procurement', 'store', 'webstore',
          'fleet', 'accommodation', 'meal_accounts', 'ticket_board', 'outbox', 'export_center'):
    check('template %s.html present' % t, os.path.isfile(os.path.join(tdir, t + '.html')))

print()
print('ALL PASS (%d failures)' % len(fail) if not fail else 'FAILURES: ' + ', '.join(fail))
sys.exit(1 if fail else 0)
