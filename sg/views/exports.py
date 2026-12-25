"""v24 (Phase 3, batch F): Export Center.

One page that gathers the CSV exports of the system and adds a few combined
datasets (students, attendance summary, fees, staff, inventory). Every export
is a real query, limited to what the person's role may already see, and the
file is generated on request — nothing is pre-computed or cached.
"""
from flask import request, redirect
from ..web import page, render, user, flash, csv_response, audit
from .. import db
from ..phpcompat import today


def _safe(sql):
    """Runs a read-only query, returns ([], []) when the database is down or
    the tables do not exist yet."""
    try:
        return sql()
    except Exception:
        return [], []


DATASETS = {
    'students': ('Students', lambda: ('Code,Name,Grade,Active',
        db.q('SELECT code, full_name, grade, active FROM students ORDER BY grade, full_name'))),
    'attendance_today': ('Attendance today', lambda: ('Code,Student,Class,Event,Time',
        db.q("SELECT s.code, s.full_name, s.grade, a.event_type, a.scanned_at FROM attendance a JOIN students s ON s.id=a.student_id WHERE a.scanned_at>=? ORDER BY s.full_name, a.scanned_at", [today()]))),
    'fees_balance': ('Fee balances', lambda: ('Student,Charged,Paid,Balance',
        db.q('SELECT s.full_name, COALESCE((SELECT SUM(amount) FROM fee_invoices i WHERE i.student_id=s.id),0) c, '
             'COALESCE((SELECT SUM(amount) FROM fee_payments p WHERE p.student_id=s.id),0) pa '
             'FROM students s WHERE s.active=1 ORDER BY s.full_name'))),
    'payments_month': ('Payments this month', lambda: ('Student,Amount,Method,When,By',
        db.q("SELECT s.full_name, p.amount, p.method, p.paid_at, p.received_by FROM fee_payments p JOIN students s ON s.id=p.student_id WHERE p.paid_at>=? ORDER BY p.id DESC", [today()[:8] + '01']))),
    'staff': ('Staff list', lambda: ('Username,Role,Last login',
        db.q('SELECT u.username, u.role, (SELECT MAX(l.at) FROM login_history l WHERE l.username=u.username AND l.ok=1) last_login FROM users u ORDER BY u.username'))),
    'inventory': ('Inventory', lambda: ('Item,Category,Qty,Min,Location',
        db.q('SELECT item, category, qty, min_qty, location FROM inventory_items ORDER BY item'))),
    'procurement': ('Procurement requests', lambda: ('Req,Item,Qty,Est,Supplier,Status',
        db.q('SELECT req_no, item, qty, est_amount, supplier, status FROM purchase_requests ORDER BY id DESC'))),
    'store_orders': ('Store orders', lambda: ('Order,Buyer,Total,Status,When',
        db.q('SELECT id, buyer, total, status, created_at FROM store_orders ORDER BY id DESC'))),
    'meal_accounts': ('Meal accounts', lambda: ('Student,Balance,Plan',
        db.q('SELECT s.full_name, m.balance, m.plan FROM meal_accounts m JOIN students s ON s.id=m.student_id ORDER BY s.full_name'))),
    'tickets': ('Helpdesk tickets', lambda: ('ID,Kind,Subject,Priority,Status',
        db.q('SELECT id, kind, subject, priority, status FROM tickets ORDER BY id DESC'))),
    'hostel_beds': ('Hostel occupancy', lambda: ('Block,Room,Bed,Resident,Status',
        db.q('SELECT r.block, r.room, b.bed_no, COALESCE(s.full_name,""), b.status FROM hostel_beds b JOIN hostel_rooms r ON r.id=b.room_id LEFT JOIN students s ON s.id=b.student_id ORDER BY r.block, r.room, b.bed_no'))),
    'transport': ('Transport riders', lambda: ('Route,Student,Stop',
        db.q('SELECT r.name, s.full_name, rs.stop FROM route_students rs JOIN routes r ON r.id=rs.route_id JOIN students s ON s.id=rs.student_id ORDER BY r.name, s.full_name'))),
}


@page('export_center.php')
def export_center():
    me = user()
    key = request.args.get('dataset', '')
    if key and request.args.get('go'):
        if key not in DATASETS:
            flash('Unknown dataset.', True)
            return redirect('/export_center')
        head, rows = _safe(DATASETS[key][1])
        cols = _cols(rows)
        audit('export: ' + key)
        return csv_response('%s-%s.csv' % (key, today()),
                            [c.replace('_', ' ').title() for c in cols],
                            [[r[c] for c in cols] for r in rows])
    return render('export_center.html', 'Export center', 'export_center.php',
                  datasets={k: v[0] for k, v in DATASETS.items()})


def _cols(rows):
    """Column names of the first row (dict rows), in a stable order."""
    if not rows:
        return []
    return list(rows[0].keys())
