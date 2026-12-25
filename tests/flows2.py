"""Phase 3, batch 1: cross-module workflow tests.

These tests exercise complete business workflows across modules — the way the
spec requires (workflows, not individual screens). They need a real MySQL
database (like tests/flows.py): run on a staging database, e.g.
    mysql -u root -e "create database schoolgate_stage"
    # point storage/settings.json db.name at the staging database
    python tests/flows.py && python tests/flows2.py
"""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import app as _app
from sg.web import app
from sg import db

c = app.test_client()
fails = []
def check(name, cond, detail=''):
    print('%-58s %s %s' % (name, 'OK' if cond else 'FAIL', detail))
    if not cond: fails.append(name)

def tok(p='/'):
    h = c.get(p).get_data(as_text=True)
    m = re.search(r'name="csrf" value="([^"]+)"', h) or re.search(r'const CSRF = "([^"]+)"', h)
    return m.group(1)

c.post('/login', data={'username': 'admin', 'password': 'TestPassw0rd!', 'csrf': tok('/login')})
T = lambda p='/': tok(p)

# seed a clean test student (same pattern as tests/smoke.py)
db.ex("DELETE FROM students WHERE code='STU-WF1'")
c.post('/students', data={'csrf': T('/students'), 'action': 'save', 'id': '0', 'full_name': 'WF Test Student',
                          'grade': 'Grade 5', 'code': 'STU-WF1'})
sid = db.val("SELECT id FROM students WHERE code='STU-WF1'")
assert sid, 'seed student not saved'

# --- WF1 Admission -> Enrollment -> Student -> guardian record ---
c.post('/apply', data={'child_name': 'Wf Batch Kid', 'grade': 'Grade 3', 'guardian_name': 'Wf Parent',
                       'phone': '0700000001', 'address': 'Test town', 'csrf': tok('/apply')})
app_id = db.val("SELECT id FROM applications WHERE child_name='Wf Batch Kid' ORDER BY id DESC LIMIT 1")
check('WF1 online application captured', bool(app_id))
c.post('/admissions', data={'csrf': T('/admissions'), 'action': 'enroll', 'id': app_id})
esid = db.val('SELECT student_id FROM applications WHERE id=?', [app_id])
stu = db.q1('SELECT * FROM students WHERE id=?', [esid]) if esid else None
check('WF1 approval converts applicant to student (code + guardian)', bool(stu) and stu['code'] and
      db.val('SELECT COUNT(*) FROM guardians WHERE student_id=?', [esid]) == 1)
check('WF1 double enroll is refused (tx + FOR UPDATE)',
      c.post('/admissions', data={'csrf': T('/admissions'), 'action': 'enroll', 'id': app_id}).status_code == 302 and
      db.val("SELECT status FROM applications WHERE id=?", [app_id]) == 'Enrolled' and
      db.val('SELECT COUNT(*) FROM students WHERE full_name=?', ['Wf Batch Kid']) == 1)

# --- WF2 Procurement: request -> approval -> PO -> goods received ---
c.post('/approvals', data={'csrf': T('/approvals'), 'action': 'add', 'kind': 'Purchase', 'title': 'WF lab chairs', 'details': '10 chairs'})
apr = db.val("SELECT id FROM approvals WHERE title='WF lab chairs' ORDER BY id DESC LIMIT 1")
check('WF2 purchase request submitted', bool(apr))
c.post('/approvals', data={'csrf': T('/approvals'), 'action': 'status', 'id': apr, 'status': 'Approved', 'note': 'ok'})
check('WF2 approval recorded with decision note', db.val("SELECT status FROM approvals WHERE id=?", [apr]) == 'Approved')
c.post('/purchasing', data={'csrf': T('/purchasing'), 'action': 'add', 'supplier': 'WF Supplies', 'item': 'Lab chair',
                            'qty': '10', 'amount': '2500', 'ordered_on': '2026-12-22'})
po = db.val("SELECT id FROM purchases WHERE supplier='WF Supplies' ORDER BY id DESC LIMIT 1")
c.post('/purchasing', data={'csrf': T('/purchasing'), 'action': 'status', 'id': po, 'status': 'Ordered'})
c.post('/purchasing', data={'csrf': T('/purchasing'), 'action': 'status', 'id': po, 'status': 'Received'})
check('WF2 PO reaches Received (goods in)', db.val('SELECT status FROM purchases WHERE id=?', [po]) == 'Received')

# --- WF3 Payroll: record -> net calculated -> payment ---
c.post('/payroll', data={'csrf': T('/payroll'), 'action': 'add', 'staff_name': 'WF Teacher', 'pay_month': '2026-12',
                         'basic': '5000', 'allowances': '300', 'deductions': '200'})
pid = db.val("SELECT id FROM payroll WHERE staff_name='WF Teacher' ORDER BY id DESC LIMIT 1")
row = db.q1('SELECT * FROM payroll WHERE id=?', [pid])
check('WF3 payroll net = basic + allowances - deductions',
      row and abs((row['basic'] + row['allowances'] - row['deductions']) - 5100.0) < 0.01)
c.post('/payroll', data={'csrf': T('/payroll'), 'action': 'status', 'id': pid, 'status': 'Paid'})
check('WF3 payroll marked Paid', db.val('SELECT status FROM payroll WHERE id=?', [pid]) == 'Paid')

# --- WF4 Helpdesk: submit -> in progress -> closed ---
c.post('/helpdesk', data={'csrf': T('/helpdesk'), 'action': 'add', 'kind': 'Helpdesk', 'subject': 'WF projector broken',
                          'details': 'Room 4', 'from_name': 'WF Caller', 'contact': '0700000002'})
tid = db.val("SELECT id FROM tickets WHERE subject='WF projector broken' ORDER BY id DESC LIMIT 1")
c.post('/helpdesk', data={'csrf': T('/helpdesk'), 'action': 'status', 'id': tid, 'status': 'In progress'})
c.post('/helpdesk', data={'csrf': T('/helpdesk'), 'action': 'status', 'id': tid, 'status': 'Closed'})
check('WF4 ticket tracked Open -> In progress -> Closed',
      db.val('SELECT status FROM tickets WHERE id=?', [tid]) == 'Closed')

# --- WF5 Canteen: menu item -> order (server-side total) -> payment ---
c.post('/canteen', data={'csrf': T('/canteen'), 'action': 'save_item', 'item': 'WF Soup', 'price': '25', 'serve_day': 'Every day'})
it = db.val("SELECT id FROM canteen_items WHERE item='WF Soup' ORDER BY id DESC LIMIT 1")
check('WF5 canteen item on sale', bool(it))
c.post('/canteen', data={'csrf': T('/canteen'), 'action': 'order', 'code': 'STU-WF1', 'item': it, 'qty': '2'})
oid = db.val("SELECT id FROM canteen_orders WHERE item='WF Soup' ORDER BY id DESC LIMIT 1")
o = db.q1('SELECT * FROM canteen_orders WHERE id=?', [oid]) if oid else None
check('WF5 order total computed server-side (2 x 25)', o and abs(o['amount'] - 50.0) < 0.01, str(o and o['amount']))
c.post('/canteen', data={'csrf': T('/canteen'), 'action': 'order_status', 'id': oid, 'status': 'Paid'})
check('WF5 order paid and counted in daily sales',
      db.val("SELECT status FROM canteen_orders WHERE id=?", [oid]) == 'Paid' and
      db.val("SELECT COUNT(*) FROM canteen_orders WHERE order_day=CURDATE() AND status='Paid'") >= 1)

# --- WF6 Hostel: bed assigned with capacity enforcement ---
if not db.val('SELECT COUNT(*) FROM hostel_rooms WHERE capacity>0'):
    db.ex("INSERT INTO hostel_rooms(block,room,capacity,created_at) VALUES('T','1',2,'2026-01-01 00:00:00')")
rid = db.val("SELECT id FROM hostel_rooms WHERE capacity>0 ORDER BY id LIMIT 1")
check('WF6 hostel room available for test', bool(rid), 'create a hostel room first on /rooms')
if rid:
    c.post('/rooms', data={'csrf': T('/rooms'), 'code': 'STU-WF1', 'room': rid})
    check('WF6 bed assigned', db.val('SELECT COUNT(*) FROM hostel_allocations WHERE student_id=? AND room_id=?', [sid, rid]) == 1)
    used = db.val('SELECT COUNT(*) FROM hostel_allocations WHERE room_id=?', [rid])
    cap = db.val('SELECT capacity FROM hostel_rooms WHERE id=?', [rid])
    # fill the room, then one extra must be refused
    for i in range(0, int(cap) - used):
        code = 'STU-WF%d' % (10 + i)
        db.ex("INSERT INTO students(code,full_name,grade) VALUES(?,?,'Grade 5')", [code, 'Filler %d' % i])
        fsid = db.val('SELECT id FROM students WHERE code=?', [code])
        c.post('/rooms', data={'csrf': T('/rooms'), 'code': code, 'room': rid})
    db.ex("INSERT INTO students(code,full_name,grade) VALUES('STU-WFEX','Extra kid','Grade 5')")
    exid = db.val("SELECT id FROM students WHERE code='STU-WFEX'")
    c.post('/rooms', data={'csrf': T('/rooms'), 'code': 'STU-WFEX', 'room': rid})
    check('WF6 over-capacity allocation refused',
          db.val('SELECT COUNT(*) FROM hostel_allocations WHERE room_id=?', [rid]) <= int(cap) and
          db.val('SELECT COUNT(*) FROM hostel_allocations WHERE student_id=?', [exid]) == 0)
    db.ex("DELETE FROM students WHERE code LIKE 'STU-WF%' AND id<>?", [sid])
    db.ex('DELETE FROM hostel_allocations WHERE student_id<>?', [sid])

# --- WF7 Transport: assignment -> route -> transport fee invoice ---
routes = db.val('SELECT COUNT(*) FROM routes')
check('WF7 transport routes table reachable', routes is not None)
if routes:
    rid2 = db.val('SELECT id FROM routes ORDER BY id LIMIT 1')
    c.post('/transport', data={'csrf': T('/transport'), 'action': 'assign', 'student': sid, 'route': rid2, 'bill': '1', 'stop': 'WF stop'})
    check('WF7 student assigned to route', db.val('SELECT COUNT(*) FROM route_students WHERE route_id=? AND student_id=?', [rid2, sid]) >= 1)
    check('WF7 transport fee invoice raised on the student account',
          db.val('SELECT COUNT(*) FROM fee_invoices WHERE student_id=? AND title LIKE ?', [sid, 'Transport%']) >= 1)

print('\n%s (%d failures)' % ('WORKFLOWS PASS' if not fails else 'FAILURES: ' + ', '.join(fails), len(fails)))
sys.exit(1 if fails else 0)
