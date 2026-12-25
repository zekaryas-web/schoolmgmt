"""v24 (Phase 3, batch B): campus operations depth.

- fleet.php          vehicles on routes, fuel logs, maintenance schedule
- accommodation.php  hostel beds, check-in / check-out, applications
- meal_accounts.php  canteen meal accounts: top-ups, balances, meal purchases

Complements the existing transport.php (routes & riders), the hostel rooms
module (hostel.php) and the canteen menu/orders page (canteen.php) — nothing
here duplicates them.
"""
from flask import request, redirect
from ..web import page, render, user, flash, csv_response, money, audit
from .. import db
from ..phpcompat import valid_date, today, now_s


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


# ---------------------------------------------------------------- Fleet

@page('fleet.php')
def fleet():
    is_admin = user()['role'] == 'admin'
    if request.method == 'POST':
        f = request.form; act = f.get('action', '')
        try:
            if act == 'vehicle':
                if not is_admin:
                    raise ValueError('Only an administrator can edit vehicles.')
                rid = int(f.get('id') or 0)
                name = (f.get('name') or '').strip()[:60]
                if not name:
                    raise ValueError('Enter the route / vehicle name.')
                try:
                    cap = max(0, min(200, int(f.get('capacity') or 0)))
                except ValueError:
                    cap = 0
                if rid:
                    db.ex('UPDATE routes SET name=?, vehicle=?, plate=?, driver=?, driver_phone=?, capacity=? WHERE id=?',
                          [name, (f.get('vehicle') or '').strip()[:40], (f.get('plate') or '').strip()[:20].upper(),
                           (f.get('driver') or '').strip()[:80], (f.get('driver_phone') or '').strip()[:30], cap, rid])
                    flash('Vehicle record updated.')
                else:
                    db.ex('INSERT INTO routes(name,vehicle,plate,driver,driver_phone,capacity,fee) VALUES(?,?,?,?,?,?,0)',
                          [name, (f.get('vehicle') or '').strip()[:40], (f.get('plate') or '').strip()[:20].upper(),
                           (f.get('driver') or '').strip()[:80], (f.get('driver_phone') or '').strip()[:30], cap])
                    flash('Vehicle registered. Set the route fee on the Transport page.')
            elif act == 'fuel':
                v = (f.get('vehicle') or '').strip()[:40]
                if not v:
                    raise ValueError('Which vehicle was fuelled?')
                d = (f.get('filled_on') or '').strip() or today()
                if not valid_date(d):
                    raise ValueError('Enter a valid date.')
                db.ex('INSERT INTO fuel_logs(vehicle,litres,cost,filled_on,odometer,created_by,created_at) VALUES(?,?,?,?,?,?,?)',
                      [v, _pos(f.get('litres'), 9999), _pos(f.get('cost')), d,
                       max(0, int(f.get('odometer') or 0)), user()['username'], now_s()])
                flash('Fuel purchase logged.')
            elif act == 'maintenance':
                v = (f.get('vehicle') or '').strip()[:40]
                if not v:
                    raise ValueError('Which vehicle was serviced?')
                db.ex('INSERT INTO vehicle_maintenance(vehicle,service_type,cost,done_on,due_on,note,created_by,created_at) VALUES(?,?,?,?,?,?,?,?)',
                      [v, (f.get('service_type') or '').strip()[:60], _pos(f.get('cost')),
                       (f.get('done_on') or '').strip() or today(), (f.get('due_on') or '').strip() or None,
                       (f.get('note') or '').strip()[:200], user()['username'], now_s()])
                flash('Maintenance record saved.')
            elif act == 'delete_fuel' and is_admin:
                db.ex('DELETE FROM fuel_logs WHERE id=?', [int(f.get('id') or 0)]); flash('Fuel entry removed.')
            elif act == 'delete_maint' and is_admin:
                db.ex('DELETE FROM vehicle_maintenance WHERE id=?', [int(f.get('id') or 0)]); flash('Maintenance record removed.')
            else:
                raise ValueError('Unknown action.')
            audit('fleet: ' + act)
        except ValueError as x:
            flash(str(x), True)
        except db.DBError:
            flash('Database error. Nothing was saved.', True)
        return redirect('/fleet')
    vehicles = db.q("SELECT r.*, (SELECT COUNT(*) FROM route_students rs WHERE rs.route_id=r.id) AS riders FROM routes r WHERE r.active=1 ORDER BY r.name")
    fuel = db.q('SELECT * FROM fuel_logs ORDER BY filled_on DESC, id DESC LIMIT 50')
    maint = db.q('SELECT * FROM vehicle_maintenance ORDER BY COALESCE(due_on, done_on) DESC, id DESC LIMIT 50')
    m_cost = float(db.val("SELECT COALESCE(SUM(cost),0) FROM fuel_logs WHERE filled_on>=?", [today()[:8] + '01']) or 0)
    f_cost = float(db.val("SELECT COALESCE(SUM(cost),0) FROM vehicle_maintenance WHERE done_on>=?", [today()[:8] + '01']) or 0)
    if 'csv' in request.args:
        return csv_response('fuel-%s.csv' % today(), ['Vehicle', 'Litres', 'Cost', 'Date', 'Odometer'],
                            [[r['vehicle'], r['litres'], r['cost'], r['filled_on'], r['odometer']] for r in fuel])
    return render('fleet.html', 'Vehicles, fuel & maintenance', 'fleet.php',
                  vehicles=vehicles, fuel=fuel, maint=maint, is_admin=is_admin,
                  fuel_cost=m_cost, maint_cost=f_cost,
                  gps_note='GPS tracking is not built into this system: this page records the fleet, fuel and maintenance. If vehicles have trackers, keep their portal open in another tab.')


# ---------------------------------------------------------------- Hostel accommodation

@page('accommodation.php')
def accommodation():
    is_admin = user()['role'] == 'admin'
    if request.method == 'POST':
        f = request.form; act = f.get('action', '')
        try:
            if act == 'add_bed':
                if not is_admin:
                    raise ValueError('Only an administrator can edit beds.')
                rid = int(f.get('room') or 0)
                room = db.q1('SELECT * FROM hostel_rooms WHERE id=?', [rid])
                if not room:
                    raise ValueError('Choose a hostel room (create rooms on the Hostel page first).')
                no = (f.get('bed_no') or '').strip()[:10]
                if not no:
                    raise ValueError('Enter the bed number.')
                if db.val('SELECT COUNT(*) FROM hostel_beds WHERE room_id=? AND bed_no=?', [rid, no]):
                    raise ValueError('Room %s already has a bed %s.' % (room['room'], no))
                db.ex('INSERT INTO hostel_beds(room_id,bed_no,status) VALUES(?,?,?)', [rid, no, 'Free'])
                flash('Bed %s added to room %s.' % (no, room['room']))
            elif act == 'delete_bed':
                if not is_admin:
                    raise ValueError('Only an administrator can delete beds.')
                bid = int(f.get('id') or 0)
                if db.val("SELECT status FROM hostel_beds WHERE id=?", [bid]) == 'Occupied':
                    raise ValueError('Check the resident out before removing the bed.')
                db.ex('DELETE FROM hostel_beds WHERE id=?', [bid]); flash('Bed removed.')
            elif act in ('checkin', 'checkout'):
                if not is_admin:
                    raise ValueError('Only an administrator checks residents in or out.')
                bid = int(f.get('id') or 0)
                with db.tx():
                    bed = db.q1('SELECT * FROM hostel_beds WHERE id=? FOR UPDATE', [bid])
                    if not bed:
                        raise ValueError('Bed not found.')
                    if act == 'checkin':
                        if bed['status'] == 'Occupied':
                            raise ValueError('That bed is already occupied.')
                        sid = int(f.get('student') or 0)
                        stu = db.q1('SELECT id, full_name, code FROM students WHERE id=? AND active=1', [sid])
                        if not stu:
                            raise ValueError('Choose an active student.')
                        n = db.exn('UPDATE hostel_beds SET student_id=?, status=?, checked_in_on=?, checked_out_on=NULL WHERE id=? AND status<>?',
                                   [sid, 'Occupied', today(), bid, 'Occupied'])
                        if not n:
                            raise ValueError('That bed was just taken by someone else.')
                        db.ex('INSERT INTO hostel_beds_log(bed_id,student_id,action,action_on,by_user,created_at) VALUES(?,?,?,?,?,?)',
                              [bid, sid, 'in', today(), user()['username'], now_s()])
                        flash('%s checked into bed %s.' % (stu['full_name'], bed['bed_no']))
                    else:
                        if bed['status'] != 'Occupied':
                            raise ValueError('That bed is not occupied.')
                        db.ex('INSERT INTO hostel_beds_log(bed_id,student_id,action,action_on,by_user,created_at) VALUES(?,?,?,?,?,?)',
                              [bid, bed['student_id'], 'out', today(), user()['username'], now_s()])
                        db.ex("UPDATE hostel_beds SET student_id=NULL, status='Free', checked_out_on=? WHERE id=?", [today(), bid])
                        flash('Checked out. The bed is free again.')
            elif act == 'bill':
                if not is_admin:
                    raise ValueError('Only an administrator can bill hostel fees.')
                rid = int(f.get('room') or 0)
                room = db.q1('SELECT * FROM hostel_rooms WHERE id=?', [rid])
                if not room or float(room['fee'] or 0) <= 0:
                    raise ValueError('Set a hostel fee on the room first (Hostel page).')
                n = 0
                with db.tx():
                    for b in db.q("SELECT student_id FROM hostel_beds WHERE room_id=? AND status='Occupied' AND student_id IS NOT NULL", [rid]):
                        n += db.exn('INSERT INTO fee_invoices(student_id,structure_id,title,amount,due_date,created_at) VALUES(?,NULL,?,?,NULL,?)',
                                    [b['student_id'], 'Hostel – ' + room['room'], room['fee'], now_s()])
                flash('Hostel fee billed to %d resident(s) of room %s.' % (n, room['room']))
            else:
                raise ValueError('Unknown action.')
            audit('accommodation: ' + act)
        except ValueError as x:
            flash(str(x), True)
        except db.DBError:
            flash('Database error. Nothing was saved.', True)
        return redirect('/accommodation')
    rooms = db.q('SELECT * FROM hostel_rooms ORDER BY block, room')
    beds = db.q('SELECT b.*, r.room, r.block, r.fee, s.full_name, s.code FROM hostel_beds b '
                'JOIN hostel_rooms r ON r.id=b.room_id LEFT JOIN students s ON s.id=b.student_id ORDER BY r.block, r.room, b.bed_no')
    log = db.q('SELECT l.*, b.bed_no, r.room, s.full_name FROM hostel_beds_log l JOIN hostel_beds b ON b.id=l.bed_id '
               'JOIN hostel_rooms r ON r.id=b.room_id LEFT JOIN students s ON s.id=l.student_id ORDER BY l.id DESC LIMIT 30')
    return render('accommodation.html', 'Hostel beds & accommodation', 'accommodation.php',
                  rooms=rooms, beds=beds, log=log, is_admin=is_admin,
                  students=db.q('SELECT id, code, full_name FROM students WHERE active=1 ORDER BY full_name'))


# ---------------------------------------------------------------- Meal accounts

@page('meal_accounts.php')
def meal_accounts():
    is_admin = user()['role'] == 'admin'
    if request.method == 'POST':
        f = request.form; act = f.get('action', '')
        try:
            if act == 'topup':
                sid = int(f.get('student') or 0)
                amt = _pos(f.get('amount'))
                with db.tx():
                    stu = db.q1('SELECT id, full_name, code FROM students WHERE id=? AND active=1 FOR UPDATE', [sid])
                    if not stu:
                        raise ValueError('Choose an active student.')
                    db.ex('INSERT INTO meal_accounts(student_id,balance,updated_at) VALUES(?,?,?) ON DUPLICATE KEY UPDATE balance=balance+?, updated_at=?',
                          [sid, amt, now_s(), amt, now_s()])
                    db.ex('INSERT INTO meal_transactions(student_id,amount,kind,ref,created_by,created_at) VALUES(?,?,?,?,?,?)',
                          [sid, amt, 'topup', (f.get('ref') or '').strip()[:60], user()['username'], now_s()])
                flash('Top-up of %s credited to %s.' % (money(amt), stu['full_name']))
            elif act == 'charge':
                # POS: pay for an item from the meal account
                sid = int(f.get('student') or 0)
                amt = _pos(f.get('amount'))
                item = (f.get('item') or '').strip()[:100]
                with db.tx():
                    acc = db.q1('SELECT * FROM meal_accounts WHERE student_id=? FOR UPDATE', [sid])
                    bal = float(acc['balance']) if acc else 0.0
                    if bal < amt:
                        raise ValueError('Balance too low: %s available, %s needed. Top up first.' % (money(bal), money(amt)))
                    db.ex('UPDATE meal_accounts SET balance=balance-?, updated_at=? WHERE student_id=?', [amt, now_s(), sid])
                    db.ex('INSERT INTO meal_transactions(student_id,amount,kind,ref,created_by,created_at) VALUES(?,?,?,?,?,?)',
                          [sid, amt, 'purchase', item, user()['username'], now_s()])
                flash('Charged %s to the meal account for %s.' % (money(amt), item or 'meal'))
            elif act == 'plan':
                if not is_admin:
                    raise ValueError('Only an administrator can change meal plans.')
                sid = int(f.get('student') or 0)
                plan = f.get('plan', '')
                if plan not in ('', 'Daily', 'Weekly', 'Monthly'):
                    raise ValueError('Unknown plan.')
                db.ex('INSERT INTO meal_accounts(student_id,plan,updated_at) VALUES(?,?,?) ON DUPLICATE KEY UPDATE plan=?, updated_at=?',
                      [sid, plan, now_s(), plan, now_s()])
                flash('Meal plan saved.')
            elif act == 'refund' and is_admin:
                sid = int(f.get('student') or 0)
                amt = _pos(f.get('amount'))
                with db.tx():
                    acc = db.q1('SELECT * FROM meal_accounts WHERE student_id=? FOR UPDATE', [sid])
                    bal = float(acc['balance']) if acc else 0.0
                    if bal < amt:
                        raise ValueError('Balance is only %s.' % money(bal))
                    db.ex('UPDATE meal_accounts SET balance=balance-?, updated_at=? WHERE student_id=?', [amt, now_s(), sid])
                    db.ex('INSERT INTO meal_transactions(student_id,amount,kind,ref,created_by,created_at) VALUES(?,?,?,?,?,?)',
                          [sid, amt, 'refund', 'cash refund', user()['username'], now_s()])
                flash('Refunded %s to the student.' % money(amt))
            else:
                raise ValueError('Unknown action.')
            audit('meal accounts: ' + act)
        except ValueError as x:
            flash(str(x), True)
        except db.DBError:
            flash('Database error. Nothing was saved.', True)
        return redirect('/meal_accounts')
    rows = db.q('SELECT m.*, s.full_name, s.code, s.grade FROM meal_accounts m JOIN students s ON s.id=m.student_id ORDER BY s.full_name')
    tx = db.q('SELECT t.*, s.full_name FROM meal_transactions t JOIN students s ON s.id=t.student_id ORDER BY t.id DESC LIMIT 30')
    tot = round(sum(float(r['balance']) for r in rows), 2)
    if 'csv' in request.args:
        return csv_response('meal-accounts-%s.csv' % today(), ['Student', 'Code', 'Grade', 'Balance', 'Plan'],
                            [[r['full_name'], r['code'], r['grade'], r['balance'], r['plan']] for r in rows])
    return render('meal_accounts.html', 'Meal accounts', 'meal_accounts.php',
                  rows=rows, tx=tx, tot=tot, is_admin=is_admin,
                  students=db.q('SELECT id, code, full_name FROM students WHERE active=1 ORDER BY full_name'))
