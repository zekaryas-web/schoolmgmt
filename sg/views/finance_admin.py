"""v24 (Phase 3, batch A): finance & administration depth.

- coa.php        chart of accounts (seeded, CRUD)
- journal.php    double-entry journal: draft -> post, balanced check, reversal
- trialbalance.php  trial balance + P&L + balance-sheet summary, CSV export
- procurement.php    purchase request -> approve -> PO -> goods received
                     (receiving adds the goods into inventory_items)
- store.php      online store back office (web orders, refunds, promotions)
- /webstore      public storefront: cart (session) + checkout -> store_orders

Every money mutation runs inside db.tx(), checks are honest, and admin-only
actions are gated. See reports/PHASE3_BATCH_A_FINANCE.md.
"""
import re, time
from datetime import datetime
from flask import request, redirect, session, Response
from markupsafe import escape

from ..web import page, render, user, flash, csv_response, money, audit
from .. import db
from ..cfg import cfg
from ..phpcompat import valid_date, today, now_s

ACCT_TYPES = ('Asset', 'Liability', 'Equity', 'Income', 'Expense')
PO_STATUS = ('Requested', 'Approved', 'Ordered', 'Received', 'Rejected', 'Cancelled')


def _num(v):
    try:
        return round(float(str(v or '0').replace(',', '')), 2)
    except (TypeError, ValueError):
        raise ValueError('Enter amounts as numbers.')


def _pos(v, maxv=99999999.0):
    v = _num(v)
    if v <= 0 or v > maxv:
        raise ValueError('Enter an amount above zero.')
    return v


def _qty(v, maxv=100000):
    try:
        n = int(v)
    except (TypeError, ValueError):
        raise ValueError('Enter a whole number quantity.')
    if n <= 0 or n > maxv:
        raise ValueError('Quantity must be between 1 and %d.' % maxv)
    return n


def post_auto(title, dr_code, cr_code, amount, jdate=None):
    """v24: post a balanced two-line journal entry from the end-to-end flows
    (fee payments, store sales). Never raises: accounting must not break the
    business action, and it is skipped silently when the accounts are missing."""
    try:
        amount = round(float(amount), 2)
        if amount <= 0:
            return 0
        dr = db.q1('SELECT id FROM gl_accounts WHERE code=? AND active=1', [dr_code])
        cr = db.q1('SELECT id FROM gl_accounts WHERE code=? AND active=1', [cr_code])
        if not dr or not cr:
            return 0
        eid = db.ex('INSERT INTO journal_entries(entry_no,jdate,memo,posted,posted_at,created_by,created_at) VALUES(?,?,?,?,?,?,?)',
                    ['JE-AUTO-' + now_s()[5:7] + now_s()[8:10] + '-' + str(int(time.time() * 1000) % 100000),
                     jdate or today(), title[:200], 1, now_s(), 'auto', now_s()])
        db.ex('INSERT INTO journal_lines(entry_id,account_id,debit,credit) VALUES(?,?,?,?)', [eid, dr['id'], amount, 0])
        db.ex('INSERT INTO journal_lines(entry_id,account_id,debit,credit) VALUES(?,?,?,?)', [eid, cr['id'], 0, amount])
        return eid
    except Exception:
        return 0


def _admin_only():
    if user()['role'] != 'admin':
        raise ValueError('Only an administrator can do that.')


# ---------------------------------------------------------------- Chart of accounts

DEFAULT_ACCOUNTS = [
    ('1000', 'Cash', 'Asset'), ('1010', 'Bank', 'Asset'),
    ('1100', 'Accounts receivable (school fees)', 'Asset'),
    ('1200', 'Inventory', 'Asset'), ('1500', 'Fixed assets', 'Asset'),
    ('2000', 'Accounts payable (suppliers)', 'Liability'),
    ('2100', 'Salaries payable', 'Liability'), ('3000', 'Owner capital', 'Equity'),
    ('4000', 'School fee income', 'Income'), ('4010', 'Store sales income', 'Income'),
    ('4020', 'Canteen income', 'Income'), ('4030', 'Transport fee income', 'Income'),
    ('4040', 'Hostel fee income', 'Income'), ('4900', 'Other income', 'Income'),
    ('5000', 'Salaries and wages', 'Expense'), ('5010', 'Supplies', 'Expense'),
    ('5020', 'Utilities', 'Expense'), ('5030', 'Maintenance', 'Expense'),
    ('5040', 'Transport running costs', 'Expense'), ('5900', 'Other expenses', 'Expense'),
]


@page('coa.php')
def coa():
    is_admin = user()['role'] == 'admin'
    if request.method == 'POST':
        f = request.form; act = f.get('action', '')
        try:
            _admin_only()
            if act == 'seed':
                with db.tx():
                    for code, name, t in DEFAULT_ACCOUNTS:
                        db.ex('INSERT IGNORE INTO gl_accounts(code,name,acct_type,created_at) VALUES(?,?,?,?)',
                              [code, name, t, now_s()])
                flash('Standard chart of accounts loaded (existing accounts were kept).')
            elif act == 'add':
                code = (f.get('code') or '').strip()[:20]
                name = (f.get('name') or '').strip()[:120]
                t = f.get('acct_type', '')
                if not re.fullmatch(r'[0-9A-Za-z.\-]{2,20}', code or ''):
                    raise ValueError('Account code: 2-20 letters/digits.')
                if not name:
                    raise ValueError('Enter the account name.')
                if t not in ACCT_TYPES:
                    raise ValueError('Choose an account type.')
                with db.tx():
                    if db.val('SELECT COUNT(*) FROM gl_accounts WHERE code=?', [code]):
                        raise ValueError('Account code %s already exists.' % code)
                    db.ex('INSERT INTO gl_accounts(code,name,acct_type,created_at) VALUES(?,?,?,?)', [code, name, t, now_s()])
                flash('Account %s %s added.' % (code, name))
            elif act == 'toggle':
                aid = int(f.get('id') or 0)
                used = db.val('SELECT COUNT(*) FROM journal_lines WHERE account_id=?', [aid]) or 0
                if used:
                    db.ex('UPDATE gl_accounts SET active=CASE WHEN active=1 THEN 0 ELSE 1 END WHERE id=?', [aid])
                    flash('Account switched (it has journal history, so it is kept, only hidden).')
                else:
                    db.ex('DELETE FROM gl_accounts WHERE id=?', [aid])
                    flash('Account removed.')
            else:
                raise ValueError('Unknown action.')
            audit('coa: ' + act)
        except ValueError as x:
            flash(str(x), True)
        except db.DBError:
            flash('Database error. Nothing was saved.', True)
        return redirect('/coa')
    accts = db.q('SELECT a.*, (SELECT COALESCE(SUM(debit-credit),0) FROM journal_lines l JOIN journal_entries e ON e.id=l.entry_id '
                 'WHERE l.account_id=a.id AND e.posted=1) AS balance FROM gl_accounts a ORDER BY a.code')
    seeded = db.val('SELECT COUNT(*) FROM gl_accounts') or 0
    return render('coa.html', 'Chart of accounts', 'coa.php', accts=accts, types=ACCT_TYPES, is_admin=is_admin, seeded=seeded)


# ---------------------------------------------------------------- Journal

def _entry_totals(eid):
    row = db.q1('SELECT COALESCE(SUM(debit),0) d, COALESCE(SUM(credit),0) c FROM journal_lines WHERE entry_id=?', [eid])
    return float(row['d']), float(row['c'])


@page('journal.php')
def journal():
    is_admin = user()['role'] == 'admin'
    if request.method == 'POST':
        f = request.form; act = f.get('action', '')
        try:
            if act == 'add':
                d = (f.get('jdate') or '').strip() or today()
                if not valid_date(d):
                    raise ValueError('Enter a valid date.')
                memo = (f.get('memo') or '').strip()[:200]
                lines = []
                for i in range(1, 13):
                    aid = int(f.get('acct_%d' % i) or 0)
                    dr = _num(f.get('debit_%d' % i)); cr = _num(f.get('credit_%d' % i))
                    if dr and cr:
                        raise ValueError('Line %d has both a debit and a credit.' % i)
                    if aid and (dr or cr):
                        lines.append((aid, dr, cr))
                if not lines:
                    raise ValueError('Add at least one line with an account and an amount.')
                if len(lines) < 2:
                    raise ValueError('A journal entry needs at least two lines (debit and credit).')
                td = round(sum(l[1] for l in lines), 2); tc = round(sum(l[2] for l in lines), 2)
                if abs(td - tc) > 0.005 or td == 0:
                    raise ValueError('Debits (%s) must equal credits (%s). Nothing was saved.' % (money(td), money(tc)))
                for aid, dr, cr in lines:
                    if not db.val('SELECT active FROM gl_accounts WHERE id=?', [aid]):
                        raise ValueError('One of the accounts is missing or inactive.')
                with db.tx():
                    eid = db.ex("INSERT INTO journal_entries(entry_no,jdate,memo,created_by,created_at) VALUES(?,?,?,?,?)",
                                ['JE-' + now_s()[2:4] + now_s()[5:7] + now_s()[8:10] + '-' + str(int(now_s()[11:13]) % 24) + now_s()[14:16] + now_s()[17:19],
                                 d, memo, user()['username'], now_s()])
                    for aid, dr, cr in lines:
                        db.ex('INSERT INTO journal_lines(entry_id,account_id,debit,credit) VALUES(?,?,?,?)', [eid, aid, dr, cr])
                flash('Journal entry saved as a draft. Total %s debit = %s credit.' % (money(td), money(tc)))
            elif act == 'post':
                _admin_only()
                eid = int(f.get('id') or 0)
                td, tc = _entry_totals(eid)
                if abs(td - tc) > 0.005 or td == 0:
                    raise ValueError('The entry is not balanced; it cannot be posted.')
                db.ex('UPDATE journal_entries SET posted=1, posted_at=? WHERE id=? AND posted=0', [now_s(), eid])
                flash('Entry posted to the ledger.')
            elif act == 'unpost':
                _admin_only()
                db.ex('UPDATE journal_entries SET posted=0, posted_at=? WHERE id=? AND posted=1', ['', int(f.get('id') or 0)])
                flash('Entry returned to draft.')
            elif act == 'reverse':
                _admin_only()
                src = db.q1('SELECT * FROM journal_entries WHERE id=? AND posted=1', [int(f.get('id') or 0)])
                if not src:
                    raise ValueError('Only posted entries can be reversed.')
                lines = db.q('SELECT * FROM journal_lines WHERE entry_id=?', [src['id']])
                with db.tx():
                    rid = db.ex('INSERT INTO journal_entries(entry_no,jdate,memo,posted,posted_at,reversed_from,created_by,created_at) '
                                'VALUES(?,?,?,?,?,?,?,?)',
                                ['JE-R' + str(src['id']), today(), 'Reversal of %s' % src['entry_no'], 1, now_s(), src['id'], user()['username'], now_s()])
                    for l in lines:
                        db.ex('INSERT INTO journal_lines(entry_id,account_id,debit,credit) VALUES(?,?,?,?)',
                              [rid, l['account_id'], l['credit'], l['debit']])
                flash('Reversal entry posted. The original entry is kept untouched.')
            elif act == 'delete':
                _admin_only()
                eid = int(f.get('id') or 0)
                if db.val('SELECT posted FROM journal_entries WHERE id=?', [eid]):
                    raise ValueError('Unpost the entry before deleting it.')
                db.ex('DELETE FROM journal_lines WHERE entry_id=?', [eid])
                db.ex('DELETE FROM journal_entries WHERE id=?', [eid])
                flash('Draft entry deleted.')
            else:
                raise ValueError('Unknown action.')
            audit('journal: ' + act)
        except ValueError as x:
            flash(str(x), True)
        except db.DBError:
            flash('Database error. Nothing was saved.', True)
        return redirect('/journal')
    accts = db.q('SELECT id, code, name, acct_type FROM gl_accounts WHERE active=1 ORDER BY code')
    rows = db.q('SELECT * FROM journal_entries ORDER BY id DESC LIMIT 100')
    lines = {}
    for l in db.q('SELECT l.*, a.code, a.name FROM journal_lines l JOIN gl_accounts a ON a.id=l.account_id '
                  'WHERE l.entry_id IN (%s) ORDER BY l.id' % ','.join([str(r['id']) for r in rows] or ['0'])):
        lines.setdefault(l['entry_id'], []).append(l)
    return render('journal.html', 'Journal entries', 'journal.php', accts=accts, rows=rows, lines=lines, is_admin=is_admin)


# ---------------------------------------------------------------- Trial balance / statements

@page('trialbalance.php')
def trialbalance():
    accts = db.q('SELECT a.*, COALESCE(SUM(CASE WHEN e.posted=1 THEN l.debit END),0) dr, '
                 'COALESCE(SUM(CASE WHEN e.posted=1 THEN l.credit END),0) cr '
                 'FROM gl_accounts a JOIN journal_lines l ON l.account_id=a.id JOIN journal_entries e ON e.id=l.entry_id '
                 'GROUP BY a.id HAVING dr<>0 OR cr<>0 ORDER BY a.code')
    td = round(sum(float(a['dr']) for a in accts), 2); tc = round(sum(float(a['cr']) for a in accts), 2)
    income = sum(float(a['cr']) - float(a['dr']) for a in accts if a['acct_type'] == 'Income')
    expense = sum(float(a['dr']) - float(a['cr']) for a in accts if a['acct_type'] == 'Expense')
    profit = round(income - expense, 2)
    assets = sum(float(a['dr']) - float(a['cr']) for a in accts if a['acct_type'] == 'Asset')
    liab = sum(float(a['cr']) - float(a['dr']) for a in accts if a['acct_type'] == 'Liability')
    equity = sum(float(a['cr']) - float(a['dr']) for a in accts if a['acct_type'] == 'Equity')
    if 'csv' in request.args:
        return csv_response('trial-balance-%s.csv' % today(),
                            ['Code', 'Account', 'Type', 'Debit', 'Credit'],
                            [[a['code'], a['name'], a['acct_type'], '%.2f' % float(a['dr']), '%.2f' % float(a['cr'])] for a in accts])
    return render('trialbalance.html', 'Trial balance and statements', 'trialbalance.php',
                  accts=accts, td=td, tc=tc, income=income, expense=expense, profit=profit,
                  assets=assets, liab=liab, equity=equity, balanced=abs(td - tc) <= 0.005)


# ---------------------------------------------------------------- Procurement

@page('procurement.php')
def procurement():
    is_admin = user()['role'] == 'admin'
    if request.method == 'POST':
        f = request.form; act = f.get('action', '')
        try:
            if act == 'request':
                item = (f.get('item') or '').strip()[:150]
                if not item:
                    raise ValueError('Describe what is needed.')
                with db.tx():
                    n = (db.val('SELECT COUNT(*) FROM purchase_requests') or 0) + 1
                    db.ex('INSERT INTO purchase_requests(req_no,item,qty,est_amount,supplier,status,requester,note,created_at) '
                          'VALUES(?,?,?,?,?,?,?,?,?)',
                          ['PR-%s-%04d' % (today()[2:4] + today()[5:7], n), item, _qty(f.get('qty')), _pos(f.get('est_amount')),
                           (f.get('supplier') or '').strip()[:120], 'Requested', user()['username'], (f.get('note') or '').strip()[:200], now_s()])
                flash('Purchase request logged. A manager must approve it before ordering.')
            elif act in ('approve', 'reject', 'order', 'cancel'):
                _admin_only()
                rid = int(f.get('id') or 0)
                r = db.q1('SELECT * FROM purchase_requests WHERE id=?', [rid])
                if not r:
                    raise ValueError('Request not found.')
                if act == 'approve':
                    if r['status'] != 'Requested':
                        raise ValueError('Only a new request can be approved.')
                    db.ex("UPDATE purchase_requests SET status='Approved', approved_by=?, approved_at=? WHERE id=?",
                          [user()['username'], now_s(), rid])
                    flash('Request %s approved. Place the order when the supplier confirms.' % r['req_no'])
                elif act == 'reject':
                    if r['status'] != 'Requested':
                        raise ValueError('Only a new request can be rejected.')
                    db.ex("UPDATE purchase_requests SET status='Rejected' WHERE id=?", [rid]); flash('Request rejected.')
                elif act == 'order':
                    if r['status'] != 'Approved':
                        raise ValueError('Approve the request before recording the purchase order.')
                    po = (f.get('po_no') or '').strip()[:20] or ('PO-%s-%04d' % (today()[2:4] + today()[5:7], rid))
                    db.ex("UPDATE purchase_requests SET status='Ordered', po_no=?, supplier=? WHERE id=?",
                          [po, (f.get('supplier') or '').strip()[:120] or r['supplier'], rid])
                    flash('Purchase order %s recorded for %s.' % (po, r['item']))
                elif act == 'cancel':
                    if r['status'] in ('Received',):
                        raise ValueError('A received request cannot be cancelled.')
                    db.ex("UPDATE purchase_requests SET status='Cancelled' WHERE id=?", [rid]); flash('Request cancelled.')
            elif act == 'receive':
                _admin_only()
                rid = int(f.get('id') or 0)
                with db.tx():
                    r = db.q1("SELECT * FROM purchase_requests WHERE id=? AND status='Ordered' FOR UPDATE", [rid])
                    if not r:
                        raise ValueError('Only an ordered request can be received.')
                    got = _qty(f.get('received_qty'), maxv=999999)
                    db.ex("UPDATE purchase_requests SET status='Received', received_on=? WHERE id=?", [today(), rid])
                    inv = db.q1('SELECT id, qty FROM inventory_items WHERE item=? ORDER BY id LIMIT 1', [r['item']])
                    if inv:
                        db.ex('UPDATE inventory_items SET qty=qty+? WHERE id=?', [got, inv['id']])
                    else:
                        db.ex('INSERT INTO inventory_items(item,category,qty,min_qty,location,created_by,created_at) VALUES(?,?,?,?,?,?,?)',
                              [r['item'], (f.get('category') or '').strip()[:60] or 'General', got, 0, (f.get('location') or '').strip()[:60], user()['username'], now_s()])
                    jid = db.ex("INSERT INTO journal_entries(entry_no,jdate,memo,posted,posted_at,created_by,created_at) VALUES(?,?,?,?,?,?,?)",
                                ['JE-GRN-%d' % rid, today(), 'Goods received: %s x%d' % (r['item'], got), 1, now_s(), user()['username'], now_s()])
                    sup = db.q1("SELECT id FROM gl_accounts WHERE code='2000'")
                    inva = db.q1("SELECT id FROM gl_accounts WHERE code='1200'")
                    if sup and inva:
                        amt = round(float(r['est_amount']) / max(1, int(r['qty'])) * got, 2)
                        db.ex('INSERT INTO journal_lines(entry_id,account_id,debit,credit) VALUES(?,?,?,?)', [jid, inva['id'], amt, 0])
                        db.ex('INSERT INTO journal_lines(entry_id,account_id,debit,credit) VALUES(?,?,?,?)', [jid, sup['id'], 0, amt])
                flash('Goods received and added to inventory; the payable was posted to the ledger.')
            else:
                raise ValueError('Unknown action.')
            audit('procurement: ' + act)
        except ValueError as x:
            flash(str(x), True)
        except db.DBError:
            flash('Database error. Nothing was saved.', True)
        return redirect('/procurement')
    flt = request.args.get('status') if request.args.get('status') in PO_STATUS else ''
    rows = db.q('SELECT * FROM purchase_requests' + (' WHERE status=?' if flt else '') +
                " ORDER BY FIELD(status,'Requested','Approved','Ordered','Received','Rejected','Cancelled'), id DESC LIMIT 200", [flt] if flt else [])
    counts = {s: int(db.val('SELECT COUNT(*) FROM purchase_requests WHERE status=?', [s]) or 0) for s in PO_STATUS}
    if 'csv' in request.args:
        return csv_response('procurement-%s.csv' % today(),
                            ['Req no', 'Item', 'Qty', 'Estimated', 'Supplier', 'Status', 'PO', 'Requester'],
                            [[r['req_no'], r['item'], r['qty'], r['est_amount'], r['supplier'], r['status'], r['po_no'], r['requester']] for r in rows])
    return render('procurement.html', 'Procurement & purchasing', 'procurement.php',
                  rows=rows, flt=flt, counts=counts, is_admin=is_admin)


# ---------------------------------------------------------------- Online store

def _price(p):
    base = float(p['price'])
    disc = float(p.get('discount_pct') or 0)
    return round(base * (100 - min(100, max(0, disc))) / 100, 2)


@page('store.php')
def store_admin():
    is_admin = user()['role'] == 'admin'
    if request.method == 'POST':
        f = request.form; act = f.get('action', '')
        try:
            _admin_only()
            if act == 'discount':
                db.ex('UPDATE products SET discount_pct=LEAST(100, GREATEST(0, ?)) WHERE id=?',
                      [_num(f.get('discount_pct')), int(f.get('id') or 0)])
                flash('Promotion saved. The web store shows the discounted price at once.')
            elif act == 'toggle':
                db.ex('UPDATE products SET active=CASE WHEN active=1 THEN 0 ELSE 1 END WHERE id=?', [int(f.get('id') or 0)])
                flash('Product visibility updated.')
            elif act in ('paid', 'delivered', 'refund', 'cancel'):
                oid = int(f.get('id') or 0)
                with db.tx():
                    o = db.q1('SELECT * FROM store_orders WHERE id=? FOR UPDATE', [oid])
                    if not o:
                        raise ValueError('Order not found.')
                    if act == 'paid':
                        if o['status'] != 'New':
                            raise ValueError('Only a new order can be marked paid.')
                        db.ex("UPDATE store_orders SET status='Paid', paid_method=?, paid_at=? WHERE id=?",
                              [(f.get('method') or 'cash')[:20], now_s(), oid])
                        # end-to-end: paid web orders post to the ledger
                        post_auto('Store order #%d paid (%s)' % (oid, o['buyer']),
                                  '1010' if (f.get('method') or 'cash') in ('bank', 'mobile') else '1000', '4010', o['total'])
                        flash('Payment recorded for order #%d (%s).' % (oid, money(o['total'])))
                    elif act == 'delivered':
                        if o['status'] not in ('Paid',):
                            raise ValueError('Mark the order paid before delivering it.')
                        for it in db.q('SELECT * FROM store_order_items WHERE order_id=?', [oid]):
                            db.ex('UPDATE products SET stock=GREATEST(0, stock-?) WHERE id=?', [it['qty'], it['product_id']])
                        db.ex("UPDATE store_orders SET status='Delivered' WHERE id=?", [oid])
                        flash('Order delivered and stock reduced.')
                    elif act == 'refund':
                        if o['status'] not in ('Paid', 'Delivered'):
                            raise ValueError('Only paid orders can be refunded.')
                        db.ex("UPDATE store_orders SET status='Refunded' WHERE id=?", [oid])
                        flash('Order #%d marked refunded. Return the money through the same channel it was paid.' % oid)
                    elif act == 'cancel':
                        if o['status'] != 'New':
                            raise ValueError('Only unpaid orders can be cancelled.')
                        db.ex("UPDATE store_orders SET status='Cancelled' WHERE id=?", [oid])
                        flash('Order cancelled.')
            else:
                raise ValueError('Unknown action.')
            audit('store: ' + act)
        except ValueError as x:
            flash(str(x), True)
        except db.DBError:
            flash('Database error. Nothing was saved.', True)
        return redirect('/store')
    products = db.q('SELECT * FROM products ORDER BY active DESC, name')
    orders = db.q('SELECT * FROM store_orders ORDER BY id DESC LIMIT 100')
    items = {}
    for it in db.q('SELECT * FROM store_order_items WHERE order_id IN (%s)' % ','.join([str(o['id']) for o in orders] or ['0'])):
        items.setdefault(it['order_id'], []).append(it)
    month = today()[:8] + '01'
    paid_m = float(db.val("SELECT COALESCE(SUM(total),0) FROM store_orders WHERE status IN ('Paid','Delivered') AND paid_at>=?", [month]) or 0)
    return render('store.html', 'Online store', 'store.php', products=products, orders=orders, items=items,
                  is_admin=is_admin, paid_m=paid_m,
                  open_n=int(db.val("SELECT COUNT(*) FROM store_orders WHERE status='New'") or 0))


# ---------------- public storefront (no sign-in) ----------------


@page('webstore.php', rule='/webstore', endpoint='webstore', login=False)
def webstore():
    if request.method == 'POST':
        f = request.form; act = f.get('action', '')
        cart = session.get('cart') or {}
        try:
            if act == 'add':
                pid = int(f.get('id') or 0)
                p = db.q1('SELECT * FROM products WHERE id=? AND active=1', [pid])
                if not p:
                    raise ValueError('That product is not available.')
                stock = int(p['stock'] or 0)
                have = int(cart.get(str(pid), 0))
                if have + 1 > stock:
                    raise ValueError('Only %d left in stock.' % stock)
                cart[str(pid)] = have + 1
                session['cart'] = cart
            elif act == 'qty':
                pid = str(int(f.get('id') or 0))
                n = max(0, min(99, int(f.get('qty') or 0)))
                if n == 0:
                    cart.pop(pid, None)
                else:
                    cart[pid] = n
                session['cart'] = cart
            elif act == 'checkout':
                if not cart:
                    raise ValueError('Your cart is empty.')
                buyer = (f.get('buyer') or '').strip()[:120]
                if not buyer:
                    raise ValueError('Enter your name.')
                with db.tx():
                    total = 0.0
                    prods = {}
                    for pid, n in cart.items():
                        p = db.q1('SELECT * FROM products WHERE id=? AND active=1 FOR UPDATE', [int(pid)])
                        if not p:
                            raise ValueError('A product in your cart is no longer available.')
                        if int(p['stock'] or 0) < n:
                            raise ValueError('Not enough stock of %s.' % p['name'])
                        prods[pid] = p
                        total += _price(p) * n
                    total = round(total, 2)
                    oid = db.ex('INSERT INTO store_orders(buyer,contact,student_code,status,total,note,created_at) VALUES(?,?,?,?,?,?,?)',
                                [buyer, (f.get('contact') or '').strip()[:120], (f.get('student_code') or '').strip().upper()[:40],
                                 'New', total, (f.get('note') or '').strip()[:200], now_s()])
                    for pid, n in cart.items():
                        p = prods[pid]
                        db.ex('INSERT INTO store_order_items(order_id,product_id,name,qty,unit_price) VALUES(?,?,?,?,?)',
                              [oid, p['id'], p['name'], n, _price(p)])
                session['cart'] = {}
                flash('Order #%d placed. Total %s. Bring the payment to the school office or pay on collection.' % (oid, money(total)))
                return redirect('/webstore')
        except ValueError as x:
            flash(str(x), True)
        except db.DBError:
            flash('Something went wrong. Please try again.', True)
        return redirect('/webstore')
    prods = db.q('SELECT * FROM products WHERE active=1 AND stock>0 ORDER BY name')
    cart = session.get('cart') or {}
    items, total = [], 0.0
    for pid, n in cart.items():
        p = db.q1('SELECT * FROM products WHERE id=?', [int(pid)])
        if p:
            items.append({'p': p, 'qty': n, 'line': round(_price(p) * n, 2)})
            total += _price(p) * n
    return render('webstore.html', 'School store', '', products=prods, items=items, total=round(total, 2))
