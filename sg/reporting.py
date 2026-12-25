"""v19: scheduled reports and housekeeping.

- build_digest(): one text block with yesterday/today's attendance, fees and
  message health. Used by the daily digest email and by `manage.py selftest`.
- send_digest(): emails the digest to the addresses configured on the Settings
  page (storage/settings.json -> 'reports'). Called by `manage.py cron-reports`,
  which the crontab runs once a day.
- archive(before): moves old attendance / audit rows into archive_* tables so
  the live tables stay small and fast. Nothing is deleted without a copy.
"""
from .phpcompat import now_s


def build_digest():
    import datetime
    from . import db
    today = datetime.date.today().isoformat()
    now = now_s()

    def v(sql, args=()):
        return db.val(sql, args)

    active = int(v('SELECT COUNT(*) FROM students WHERE active=1') or 0)
    inside = int(v('SELECT COUNT(*) FROM students WHERE is_inside=1 AND active=1') or 0)
    scans_today = int(v('SELECT COUNT(*) FROM attendance WHERE DATE(scanned_at)=?', [today]) or 0)
    ins = int(v("SELECT COUNT(*) FROM attendance WHERE DATE(scanned_at)=? AND event_type='in'", [today]) or 0)
    outs = int(v("SELECT COUNT(*) FROM attendance WHERE DATE(scanned_at)=? AND event_type='out'", [today]) or 0)
    no_show = max(active - ins, 0)
    billed = float(v("SELECT COALESCE(SUM(amount),0) FROM fee_invoices WHERE created_at>=?", [today]) or 0)
    collected = float(v("SELECT COALESCE(SUM(amount),0) FROM fee_payments WHERE DATE(paid_at)=?", [today]) or 0)
    outstanding = float(v('SELECT COALESCE(SUM(i.amount),0)-COALESCE((SELECT SUM(p.amount) FROM fee_payments p),0) FROM fee_invoices i') or 0)
    pending = int(v("SELECT COUNT(*) FROM notifications WHERE status='pending'") or 0)
    failed = int(v("SELECT COUNT(*) FROM notifications WHERE status='failed'") or 0)

    absent_rows = []
    try:
        absent_rows = db.q(
            "SELECT s.id, s.full_name, s.grade FROM students s "
            "WHERE s.active=1 AND NOT EXISTS (SELECT 1 FROM attendance a WHERE a.student_id=s.id AND DATE(a.scanned_at)=? AND a.event_type='in') "
            "ORDER BY s.grade, s.full_name LIMIT 30", [today])
    except Exception:
        pass

    lines = [
        'School Gate daily digest — %s' % today,
        '',
        'Attendance: %d student(s) arrived, %d left, %d scans total.' % (ins, outs, scans_today),
        'Inside campus now: %d of %d active students.' % (inside, active),
        'Not yet arrived: %d.' % no_show,
        'Fees today: collected %.2f (billed %.2f). Outstanding overall: %.2f.' % (collected, billed, outstanding),
        'Messages: %d pending, %d failed.' % (pending, failed),
    ]
    if absent_rows:
        lines.append('')
        lines.append('First %d not-yet-arrived students:' % min(len(absent_rows), 30))
        for r in absent_rows:
            lines.append('  #%(id)s %(full_name)s (%(grade)s)' % r)
    if pending or failed:
        lines.append('')
        lines.append('Tip: run `python manage.py cron-send` every minute (see README) to retry waiting messages.')
    return '\n'.join(lines), {'inside': inside, 'active': active, 'scans_today': scans_today,
                              'no_show': no_show, 'collected': collected, 'outstanding': outstanding,
                              'pending': pending, 'failed': failed, 'at': now}


def send_digest():
    from .cfg import cfg
    from .messaging import smtp_send, SendError
    rep = cfg('reports') or {}
    emails = [e.strip() for e in str(rep.get('emails', '')).replace(';', ',').split(',') if '@' in e]
    if not emails:
        return 'No recipients configured (Settings -> Scheduled reports).'
    text, _ = build_digest()
    mail = cfg('email')
    errs = []
    for e in emails:
        try:
            smtp_send(mail, e, 'School Gate daily digest', text)
        except SendError as x:
            errs.append('%s: %s' % (e, x))
    return ('Digest sent to %d recipient(s).' % len(emails)) + ((' Errors: ' + ' | '.join(errs)) if errs else '')


def archive(before_date):
    """Move attendance/audit/notification rows older than `before_date` into
    the archive tables, then delete them from the live tables."""
    import datetime
    from . import db
    if isinstance(before_date, str):
        before_date = datetime.date.fromisoformat(before_date)
    cutoff = before_date.isoformat() + ' 00:00:00'
    moved = {}
    for live, arc, cols, when in (
            ('attendance', 'archive_attendance', 'id,student_id,event_type,scanned_at,device,verified_by', 'scanned_at'),
            ('audit_log', 'archive_audit_log', 'id,at,username,ip,action', 'at'),
            ('notifications', 'archive_notifications',
             'id,attendance_id,guardian_id,channel,destination,message,status,created_at,sent_at', 'created_at')):
        rows = db.q('SELECT %s FROM %s WHERE %s < ? LIMIT 50000' % (cols, live, when), [cutoff])
        n = 0
        for r in rows:
            ph = ','.join('?' * len(r))
            db.ex('INSERT IGNORE INTO %s (%s) VALUES (%s)' % (arc, ','.join(r.keys()), ph), list(r.values()))
            n += 1
        if n:
            db.exn('DELETE FROM %s WHERE %s < ? LIMIT %d' % (live, when, n), [cutoff])
        moved[live] = n
    return moved
