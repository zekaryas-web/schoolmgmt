"""Fees, receipts and attendance reports."""
import re
from datetime import datetime, timedelta
from flask import request, redirect, Response
from markupsafe import Markup, escape

from ..web import page, render, user, flash, csv_response, money
from .. import db
from ..cfg import cfg
from ..messaging import notify_guardians
from ..phpcompat import valid_date, today, now_s, to_dt
from .people import fee_summary


def _amount(v):
    try:
        v = round(float(str(v or '0').replace(',', '')), 2)
    except ValueError:
        v = 0
    if v <= 0 or v > 99999999:
        raise ValueError('Enter an amount above zero.')
    return v


@page('fees.php')
def fees():
    grades = db.col("SELECT DISTINCT grade FROM students WHERE active=1 AND grade<>'' ORDER BY grade")
    if request.method == 'POST':
        f = request.form; act = f.get('action', ''); go = '/fees'
        try:
            if act == 'structure':
                name = (f.get('name') or '').strip(); due = (f.get('due') or '').strip()
                if not name: raise ValueError('Enter a name for the fee.')
                if due and not valid_date(due): raise ValueError('Enter a valid due date.')
                db.ex('INSERT INTO fee_structures(name,amount,grade,due_date,created_at) VALUES(?,?,?,?,?)', [name[:120], _amount(f.get('amount')), (f.get('grade') or '').strip(), due or None, now_s()])
                flash('Fee created. Press “Bill students” to add it to their accounts.')
            elif act == 'bill':
                fs = db.q1('SELECT * FROM fee_structures WHERE id=?', [int(f.get('id') or 0)])
                if not fs: raise ValueError('Fee not found.')
                n = 0
                with db.tx():
                    for sid in db.col("SELECT id FROM students WHERE active=1 AND (?='' OR grade=?)", [fs['grade'], fs['grade']]):
                        n += db.exn('INSERT IGNORE INTO fee_invoices(student_id,structure_id,title,amount,due_date,created_at) VALUES(?,?,?,?,?,?)', [sid, fs['id'], fs['name'], fs['amount'], fs['due_date'], now_s()])
                flash('Billed %d student(s). Students already billed for this fee were skipped.' % n)
            elif act == 'delete_structure':
                db.ex('DELETE FROM fee_structures WHERE id=?', [int(f.get('id') or 0)]); flash('Fee removed. Invoices already created stay on the accounts.')
            elif act == 'invoice':
                title = (f.get('title') or '').strip(); due = (f.get('due') or '').strip()
                if not title: raise ValueError('Enter what the charge is for.')
                if due and not valid_date(due): raise ValueError('Enter a valid due date.')
                db.ex('INSERT INTO fee_invoices(student_id,structure_id,title,amount,due_date,created_at) VALUES(?,NULL,?,?,?,?)', [int(f.get('student') or 0), title[:120], _amount(f.get('amount')), due or None, now_s()])
                flash('Charge added.')
            elif act == 'pay':
                method = f.get('method') if f.get('method') in ('cash', 'bank', 'mobile', 'other') else 'cash'
                pid = db.ex('INSERT INTO fee_payments(student_id,amount,method,reference,note,paid_at,received_by) VALUES(?,?,?,?,?,?,?)',
                            [int(f.get('student') or 0), _amount(f.get('amount')), method, (f.get('reference') or '').strip()[:60], (f.get('note') or '').strip()[:200], now_s(), user()['username']])
                # v24: end-to-end — every fee payment posts to the accounting ledger
                from .finance_admin import post_auto
                post_auto('Fee payment #%d (%s)' % (pid, method), '1010' if method in ('bank', 'mobile') else '1000', '4000', f.get('amount'))
                go = '/receipt?id=%d' % pid
            elif act == 'remind':
                sid = int(f.get('student') or 0); s = db.q1('SELECT full_name FROM students WHERE id=?', [sid]); fs = fee_summary(sid)
                if not s or fs['balance'] <= 0: raise ValueError('This student has no balance to remind about.')
                sent, errs = notify_guardians(sid, '%s: school fees for %s have an unpaid balance of %s. Please pay at the school office. Thank you.' % (cfg('school_name'), s['full_name'], money(fs['balance'])), cfg('school_name') + ' fee reminder')
                flash('Reminder sent to %d contact(s).' % sent + (' Failed: ' + '; '.join(errs[:2]) if errs else ''), bool(errs) and not sent)
            elif act == 'void':
                db.ex('DELETE FROM fee_payments WHERE id=?', [int(f.get('id') or 0)]); flash('Payment removed.')
        except db.DBError:
            flash('Database error. Nothing was saved.', True)
        except ValueError as x:
            flash(str(x), True)
        return redirect(go)
    only = bool(request.args.get('owing')); gf = (request.args.get('grade') or '').strip()
    bal = []; tc = tp = 0.0
    for r in db.q("SELECT s.id,s.code,s.full_name,s.grade, COALESCE((SELECT SUM(amount) FROM fee_invoices i WHERE i.student_id=s.id),0) AS charged, COALESCE((SELECT SUM(amount) FROM fee_payments p WHERE p.student_id=s.id),0) AS paid FROM students s WHERE s.active=1 AND (?='' OR s.grade=?) ORDER BY s.grade, s.full_name", [gf, gf]):
        b = float(r['charged']) - float(r['paid'])
        if only and b <= 0: continue
        r['balance'] = b; bal.append(r); tc += float(r['charged']); tp += float(r['paid'])
    if 'csv' in request.args:
        return csv_response('fees-%s.csv' % today(), ['ID', 'Student', 'Grade', 'Charged', 'Paid', 'Balance'], [[r['code'], r['full_name'], r['grade'], r['charged'], r['paid'], '%.2f' % r['balance']] for r in bal])
    return render('fees.html', 'Fees', 'fees.php', grades=grades, only=only, gf=gf, bal=bal, tc=tc, tp=tp,
                  structs=db.q('SELECT * FROM fee_structures ORDER BY id DESC LIMIT 50'),
                  pays=db.q('SELECT p.*, s.full_name FROM fee_payments p JOIN students s ON s.id=p.student_id ORDER BY p.id DESC LIMIT 15'),
                  students=db.q('SELECT id,code,full_name FROM students WHERE active=1 ORDER BY full_name'))


@page('receipt.php', rule='/receipt', methods=('GET',))
def receipt():
    if not request.args.get('id'):
        flash('Open a payment to print its receipt.'); return redirect('/fees')
    p = db.q1('SELECT p.*, s.full_name, s.code, s.grade FROM fee_payments p JOIN students s ON s.id=p.student_id WHERE p.id=?', [int(request.args.get('id') or 0)])
    if not p: return Response('Receipt not found.', 404)
    return render('receipt.html', 'Receipt', 'fees.php', p=p, fs=fee_summary(int(p['student_id'])), no=str(p['id']).zfill(6))


# ---------------- attendance reports ----------------
def _leave_days(frm, to):
    out = {}
    for l in db.q('SELECT student_id, from_date, to_date FROM leaves WHERE to_date>=? AND from_date<=?', [frm, to]):
        d = max(to_dt(l['from_date']), to_dt(frm)); end = min(to_dt(l['to_date']), to_dt(to))
        while d <= end:
            out.setdefault(int(l['student_id']), {})[d.strftime('%Y-%m-%d')] = True; d += timedelta(days=1)
    return out


def _first_entries(frm, to):
    by = {}; opened = set()
    for r in db.q("SELECT student_id, DATE(scanned_at) AS d, MIN(TIME(scanned_at)) AS t FROM attendance WHERE event_type='in' AND scanned_at BETWEEN ? AND ? GROUP BY student_id, DATE(scanned_at)", [frm + ' 00:00:00', to + ' 23:59:59']):
        by.setdefault(int(r['student_id']), {})[r['d']] = r['t'][:5]; opened.add(r['d'])
    return by, sorted(opened)


@page('reports.php', methods=('GET',))
def reports():
    a = request.args
    typ = a.get('type') if a.get('type') in ('daily', 'summary', 'grades') else 'daily'
    date = a.get('date') if valid_date(a.get('date')) else today()
    frm = a.get('from') if valid_date(a.get('from')) else datetime.now().strftime('%Y-%m-01')
    to = a.get('to') if valid_date(a.get('to')) else today()
    if to < frm: frm, to = to, frm
    if (to_dt(to) - to_dt(frm)).days > 366: frm = (to_dt(to) - timedelta(days=366)).strftime('%Y-%m-%d')
    late = a.get('late') if re.fullmatch(r'\d\d:\d\d', a.get('late') or '') else '08:00'
    grade = (a.get('grade') or '').strip(); sort = 'late' if a.get('sort') == 'late' else 'name'
    grades = db.col("SELECT DISTINCT grade FROM students WHERE active=1 AND grade<>'' ORDER BY grade")
    rows = []; summary = ''; fname = 'report.csv'
    if typ == 'daily':
        away = _leave_days(date, date); count = {'On time': 0, 'Late': 0, 'No entry': 0, 'On leave': 0}; inside = 0
        for r in db.q("SELECT s.id, s.code, s.full_name, s.grade, s.is_inside, MIN(CASE WHEN a.event_type='in' THEN a.scanned_at END) AS first_in, MAX(CASE WHEN a.event_type='out' THEN a.scanned_at END) AS last_out FROM students s LEFT JOIN attendance a ON a.student_id=s.id AND DATE(a.scanned_at)=? WHERE s.active=1 AND (?='' OR s.grade=?) GROUP BY s.id, s.code, s.full_name, s.grade, s.is_inside ORDER BY s.grade, s.full_name", [date, grade, grade]):
            tin = r['first_in'][11:16] if r['first_in'] else ''
            status = ('On leave' if date in away.get(int(r['id']), {}) else 'No entry') if tin == '' else ('Late' if tin > late else 'On time')
            count[status] += 1; inside += int(r['is_inside'])
            rows.append([r['code'], r['full_name'], r['grade'] or '', status, tin, r['last_out'][11:16] if r['last_out'] else ''])
        head = ['ID', 'Student', 'Grade', 'Status', 'First entry', 'Last exit']; fname = 'attendance-%s.csv' % date
        summary = Markup('<strong>%d</strong> on time · <strong>%d</strong> late · <strong>%d</strong> with no entry · <strong>%d</strong> on leave · <strong>%d</strong> inside now' % (count['On time'], count['Late'], count['No entry'], count['On leave'], inside))
    elif typ == 'summary':
        by, opened = _first_entries(frm, to); lv = _leave_days(frm, to); lst = []
        for r in db.q("SELECT id, code, full_name, grade FROM students WHERE active=1 AND (?='' OR grade=?) ORDER BY grade, full_name", [grade, grade]):
            i = int(r['id']); days = by.get(i, {}); present = len(days); nlate = sum(1 for t in days.values() if t > late)
            leave = sum(1 for d in opened if d not in days and d in lv.get(i, {})); absent = max(0, len(opened) - present - leave)
            pct = round(present / len(opened) * 100) if opened else 0
            lst.append(([r['code'], r['full_name'], r['grade'] or '', present, nlate, leave, absent, '%d%%' % pct], nlate, absent))
        if sort == 'late': lst.sort(key=lambda x: (-x[1], -x[2]))
        rows = [x[0] for x in lst]
        head = ['ID', 'Student', 'Grade', 'Present days', 'Late days', 'Leave days', 'Absent days', 'Attendance']; fname = 'summary-%s-to-%s.csv' % (frm, to)
        summary = Markup('School was open on <strong>%d</strong> days between %s and %s. “Late” means a first entry after %s.' % (len(opened), escape(frm), escape(to), escape(late)))
    else:
        by, _o = _first_entries(date, date); lv = _leave_days(date, date); g = {}
        for r in db.q('SELECT id, grade FROM students WHERE active=1 ORDER BY grade'):
            k = r['grade'] or '(no grade)'; i = int(r['id']); x = g.setdefault(k, {'total': 0, 'in': 0, 'late': 0, 'leave': 0}); x['total'] += 1
            if date in by.get(i, {}):
                x['in'] += 1
                if by[i][date] > late: x['late'] += 1
            elif date in lv.get(i, {}): x['leave'] += 1
        for k, v in g.items():
            rows.append([k, v['total'], v['in'], v['late'], v['leave'], v['total'] - v['in'] - v['leave'], '%d%%' % (round(v['in'] / v['total'] * 100) if v['total'] else 0)])
        head = ['Grade', 'Students', 'Arrived', 'Late', 'On leave', 'Absent', 'Attendance']; fname = 'grades-%s.csv' % date
        summary = 'Attendance by class for %s.' % date
    if 'csv' in a: return csv_response(fname, head, rows)
    return render('reports.html', 'Reports', 'reports.php', typ=typ, date=date, frm=frm, to=to, late=late, grade=grade, sort=sort, grades=grades, rows=rows, head=head, summary=summary,
                  tabs=[('daily', 'Daily'), ('summary', 'Period summary'), ('grades', 'By class')])
