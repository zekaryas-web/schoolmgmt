#!/usr/bin/env python3
"""Command line tasks.
  python manage.py create-admin USERNAME PASSWORD     first admin (password 8+ characters)
  python manage.py cron-send                          retry waiting messages (run every minute from cron)
  python manage.py init-db                            create the extra tables (schema_v2 ... v19)
  python manage.py create-token LABEL [SCOPES]        API token for /api/v2 (scopes: read gate, default read)
  python manage.py list-tokens                        show API tokens
  python manage.py revoke-token ID                    revoke an API token
  python manage.py reset-password USERNAME NEWPASS    set a password without email (8+ characters)
  python manage.py cron-reports                       email the daily digest (run once a day from cron)
  python manage.py digest                             print the daily digest to the screen (no email)
  python manage.py archive YYYY-MM-DD                 move rows older than that date into archive tables
  python manage.py selftest                           check database integrity and configuration
  python manage.py backup [FILE]                      dump the database to a .sql file (default: backups/)
  python manage.py stats                              quick counts of students, staff, scans and fees
"""
import hashlib, secrets, sys


def main(argv):
    from sg import cfg as C, db
    C.apply_timezone()
    cmd = argv[1] if len(argv) > 1 else ''
    if cmd == 'create-admin':
        if len(argv) < 4 or len(argv[3]) < 8:
            print('Usage: python manage.py create-admin USERNAME PASSWORD (8+ characters)'); return 1
        from sg.web import hash_password
        db.ex("INSERT INTO users(username,password_hash,role) VALUES(?,?, 'admin')", [argv[2], hash_password(argv[3])])
        print("Admin '%s' created." % argv[2]); return 0
    if cmd == 'cron-send':
        from sg.messaging import send_pending
        print('%d message(s) sent.' % send_pending(None, 200)); return 0
    if cmd == 'create-token':
        if len(argv) < 3:
            print('Usage: python manage.py create-token LABEL [read|gate ...]'); return 1
        label = argv[2]
        scopes = ' '.join(argv[3:]) or 'read'
        for s in scopes.split():
            if s not in ('read', 'gate'):
                print('Unknown scope %r (allowed: read, gate).' % s); return 1
        raw = 'sg13_' + secrets.token_hex(24)
        h = hashlib.sha256(raw.encode()).hexdigest()
        tid = db.ex('INSERT INTO api_tokens(token_hash,label,scopes) VALUES(?,?,?)', [h, label[:80], scopes])
        print('Token #%d created for %r (scopes: %s).' % (tid, label, scopes))
        print('Bearer token (shown once, store it now): %s' % raw)
        return 0
    if cmd == 'list-tokens':
        rows = db.q('SELECT id,label,scopes,created_at,last_used,revoked FROM api_tokens ORDER BY id')
        for r in rows:
            print('#%(id)s %(label)s [%(scopes)s] created %(created_at)s last_used %(last_used)s%(rev)s'
                  % dict(r, rev=' REVOKED' if r['revoked'] else ''))
        print('%d token(s).' % len(rows)); return 0
    if cmd == 'revoke-token':
        if len(argv) < 3 or not argv[2].isdigit():
            print('Usage: python manage.py revoke-token ID'); return 1
        n = db.exn('UPDATE api_tokens SET revoked=1 WHERE id=?', [int(argv[2])])
        print('%s token #%s.' % ('Revoked' if n else 'No such', argv[2])); return 0
    if cmd == 'reset-password':
        if len(argv) < 4 or len(argv[3]) < 8:
            print('Usage: python manage.py reset-password USERNAME NEWPASSWORD (8+ characters)'); return 1
        from sg.web import hash_password
        n = db.exn('UPDATE users SET password_hash=? WHERE username=?', [hash_password(argv[3]), argv[2]])
        db.ex('DELETE FROM password_resets WHERE username=?', [argv[2]])
        print('%s password for %r.' % ('Reset' if n else 'No such user:', argv[2])); return 0
    if cmd == 'init-db':
        db.conn(); print('Tables are ready.'); return 0
    if cmd == 'backup':
        import os, subprocess
        target = argv[2] if len(argv) > 2 else os.path.join('backups', 'school-gate-%s.sql' % __import__('datetime').date.today())
        d = C.cfg('db')
        env = dict(os.environ, MYSQL_PWD=str(d.get('pass', '')))
        cmdv = ['mysqldump', '-h', str(d.get('host', '127.0.0.1')), '-P', str(d.get('port', 3306)),
                '-u', str(d.get('user', 'root')), '--single-transaction', '--routines', str(d.get('name', 'school_gate'))]
        try:
            os.makedirs(os.path.dirname(os.path.abspath(target)) or '.', exist_ok=True)
            with open(target, 'w') as fh:
                subprocess.run(cmdv, stdout=fh, stderr=subprocess.PIPE, check=True, env=env)
            print('Backup written to %s' % target); return 0
        except FileNotFoundError:
            print('mysqldump was not found. Install mysql-client, or use the Backup button on the Security page (it needs no extra tools).'); return 1
        except subprocess.CalledProcessError as x:
            print('Dump failed: %s' % x.stderr.decode(errors='replace').strip()); return 1
    if cmd == 'cron-reports':
        from sg.reporting import send_digest
        print(send_digest()); return 0
    if cmd == 'digest':
        from sg.reporting import build_digest
        text, _k = build_digest()
        print(text); return 0
    if cmd == 'archive':
        from sg.reporting import archive as _archive
        if len(argv) < 3:
            print('Usage: python manage.py archive YYYY-MM-DD  (rows older than that date are copied to archive_* tables and removed from the live tables)'); return 1
        try:
            moved = _archive(argv[2])
        except ValueError:
            print('Bad date %r — use YYYY-MM-DD.' % argv[2]); return 1
        print('Archived: ' + ', '.join('%s: %d row(s)' % kv for kv in moved.items())); return 0
    if cmd == 'selftest':
        from sg.reporting import build_digest
        from sg.cfg import cfg as _cfg
        failed = [False]
        def say(label, good, detail=''):
            print('%-46s %s %s' % (label, 'OK  ' if good else 'FAIL', detail))
            if not good:
                failed[0] = True
        # Referential integrity: rows pointing at missing students
        for t in ('attendance', 'guardians', 'fee_invoices', 'fee_payments'):
            try:
                n = int(db.val('SELECT COUNT(*) FROM %s WHERE student_id NOT IN (SELECT id FROM students)' % t) or 0)
                say('Orphan rows in %s' % t, n == 0, ('%d row(s) with no student' % n) if n else '')
            except Exception as x:
                say('Integrity check %s' % t, False, str(x)[:100])
        # Students inside campus who never arrived today (stale state)
        try:
            n = int(db.val("SELECT COUNT(*) FROM students WHERE is_inside=1 AND active=1 AND NOT EXISTS (SELECT 1 FROM attendance a WHERE a.student_id=students.id AND a.event_type='in' AND a.scanned_at>=CURDATE())") or 0)
            say('Students marked inside without a scan today', n == 0, ('%d stale record(s) — run rollover or a manual out-scan' % n) if n else '')
        except Exception as x:
            say('Inside-state check', False, str(x)[:100])
        # Notifications stuck pending
        try:
            n = int(db.val("SELECT COUNT(*) FROM notifications WHERE status='pending'") or 0)
            say('Notification queue empty', n == 0, ('%d waiting — is cron-send installed?' % n) if n else '')
        except Exception as x:
            say('Notification queue check', False, str(x)[:100])
        # Digest math works end to end
        try:
            text, k = build_digest()
            say('Daily digest builds', True, 'inside=%d scans=%d outstanding=%.2f' % (k['inside'], k['scans_today'], k['outstanding']))
        except Exception as x:
            say('Daily digest builds', False, str(x)[:120])
        from sg.cfg import cfg as _c2
        mail = _c2('email'); sms = _c2('sms')
        say('SMS provider configured', sms.get('provider') != 'log', 'provider: %s' % sms.get('provider'))
        say('Email mode configured', mail.get('mode') != 'log', 'mode: %s' % mail.get('mode'))
        print('\nResult: %s' % ('ALL CHECKS PASSED' if not failed[0] else 'PROBLEMS FOUND (see FAIL lines above)'))
        return 0 if not failed[0] else 1
    if cmd == 'stats':
        def v(sql):
            return int(db.val(sql) or 0)
        billed = float(db.val('SELECT COALESCE(SUM(amount),0) FROM fee_invoices') or 0)
        paid = float(db.val('SELECT COALESCE(SUM(amount),0) FROM fee_payments') or 0)
        print('Students (active) : %d' % v('SELECT COUNT(*) FROM students WHERE active=1'))
        print('Staff users       : %d' % v('SELECT COUNT(*) FROM users'))
        print("Inside now        : %d" % v('SELECT COUNT(*) FROM students WHERE is_inside=1 AND active=1'))
        print("Scans today       : %d" % v('SELECT COUNT(*) FROM attendance WHERE DATE(scanned_at)=CURDATE()'))
        print('Fees billed       : %.2f' % billed)
        print('Fees collected    : %.2f' % paid)
        print('Fees outstanding  : %.2f' % (billed - paid))
        return 0
    print(__doc__); return 1


if __name__ == '__main__':
    sys.exit(main(sys.argv))
