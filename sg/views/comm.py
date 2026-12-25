"""v24 (Phase 3, batch C): communication depth.

- ticket_board.php  helpdesk queue with priorities and response-time SLA;
                    complements the tickets page (which logs and replies).
- outbox.php        delivery report for outgoing SMS / email notifications.

SLA rule (visible on the page): High priority tickets must be answered within
4 hours, Normal within 24 hours, Low within 72 hours. Overdue tickets are
marked and count as escalations.
"""
from datetime import datetime, timedelta
from flask import request, redirect
from ..web import page, render, user, flash, csv_response, audit
from .. import db
from ..phpcompat import now_s, to_dt, today

SLA_HOURS = {'High': 4, 'Normal': 24, 'Low': 72}
PRIORITIES = ('High', 'Normal', 'Low')


def _due_for(priority, created_at):
    h = SLA_HOURS.get(priority, 24)
    try:
        t = to_dt(created_at) + timedelta(hours=h)
        return t.strftime('%Y-%m-%d %H:%M:%S')
    except Exception:
        return None


@page('ticket_board.php')
def ticket_board():
    is_admin = user()['role'] == 'admin'
    if request.method == 'POST':
        f = request.form; act = f.get('action', ''); tid = int(f.get('id') or 0)
        try:
            t = db.q1('SELECT * FROM tickets WHERE id=?', [tid])
            if not t:
                raise ValueError('Ticket not found.')
            if act == 'priority':
                p = f.get('priority', '')
                if p not in PRIORITIES:
                    raise ValueError('Unknown priority.')
                due = _due_for(p, t['created_at'])
                db.ex('UPDATE tickets SET priority=?, due_at=? WHERE id=?', [p, due, tid])
                flash('Priority set to %s — first reply due within %d hour(s).' % (p, SLA_HOURS[p]))
            elif act == 'progress':
                db.ex("UPDATE tickets SET status='In progress' WHERE id=? AND status='Open'", [tid])
                flash('Ticket moved to In progress.')
            elif act == 'resolve':
                db.ex("UPDATE tickets SET status='Closed', resolved_at=? WHERE id=?", [now_s(), tid])
                flash('Ticket resolved.')
            elif act == 'reopen':
                db.ex("UPDATE tickets SET status='Open', resolved_at=NULL WHERE id=?", [tid])
                flash('Ticket reopened.')
            else:
                raise ValueError('Unknown action.')
            audit('ticket board: ' + act)
        except ValueError as x:
            flash(str(x), True)
        except db.DBError:
            flash('Database error. Nothing was saved.', True)
        return redirect('/ticket_board')
    rows = db.q("SELECT * FROM tickets ORDER BY FIELD(status,'Open','In progress','Closed'), id DESC LIMIT 200")
    now = now_s()
    for t in rows:
        t['overdue'] = bool(t['status'] != 'Closed' and t['due_at'] and t['due_at'] < now)
        t['answered'] = bool(t['first_reply_at'] or t['reply'])
        t['age_h'] = max(0, int((to_dt(now) - to_dt(t['created_at'])).total_seconds() // 3600)) if t['created_at'] else 0
    open_n = sum(1 for t in rows if t['status'] != 'Closed')
    overdue_n = sum(1 for t in rows if t['overdue'])
    if 'csv' in request.args:
        return csv_response('tickets-%s.csv' % today(),
                            ['ID', 'Kind', 'Subject', 'From', 'Priority', 'Status', 'Due', 'Overdue'],
                            [[t['id'], t['kind'], t['subject'], t['from_name'], t['priority'], t['status'], t['due_at'] or '', 'yes' if t['overdue'] else ''] for t in rows])
    return render('ticket_board.html', 'Helpdesk queue & SLA', 'ticket_board.php',
                  rows=rows, open_n=open_n, overdue_n=overdue_n, sla=SLA_HOURS, is_admin=is_admin)


@page('outbox.php')
def outbox():
    is_admin = user()['role'] == 'admin'
    if request.method == 'POST':
        act = request.form.get('action', '')
        try:
            if not is_admin:
                raise ValueError('Only an administrator can do that.')
            if act == 'retry':
                n = db.exn("UPDATE notifications SET status='pending', error=NULL WHERE status='failed' AND attempts<3")
                flash('%d failed message(s) queued for another try. The sender picks them up automatically.' % n)
            elif act == 'purge':
                db.ex("DELETE FROM notifications WHERE status='sent' AND sent_at < ?", [(datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d %H:%M:%S')])
                flash('Sent messages older than 30 days were cleared.')
            else:
                raise ValueError('Unknown action.')
            audit('outbox: ' + act)
        except ValueError as x:
            flash(str(x), True)
        except db.DBError:
            flash('Database error. Nothing was saved.', True)
        return redirect('/outbox')
    stats = []
    for ch in ('sms', 'email'):
        for st in ('pending', 'sent', 'failed'):
            try:
                n = int(db.val('SELECT COUNT(*) FROM notifications WHERE channel=? AND status=?', [ch, st]) or 0)
            except db.DBError:
                n = 0
            if n:
                stats.append((ch.upper(), st, n))
    try:
        recent = db.q('SELECT * FROM notifications ORDER BY id DESC LIMIT 60')
    except db.DBError:
        recent = []
    return render('outbox.html', 'Delivery report', 'outbox.php', stats=stats, recent=recent, is_admin=is_admin)
