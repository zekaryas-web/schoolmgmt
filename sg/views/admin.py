"""Users, roles, devices, security/backup, settings."""
import hashlib, os, re, secrets
from datetime import datetime
from flask import request, redirect, session, Response

from ..navdb import tree
from ..web import (app, page, render, user, flash, hash_password, role_list, menu_groups, ADMIN_LOCKED, is_https, audit)
from .. import cfg as C, db
from ..cfg import cfg, save_settings, ca_bundle, device_key_ok
from ..messaging import send_sms, send_email, net_diag, https_diag
from ..phpcompat import normalize_phone, valid_email, now_s


@page('users.php')
def users():
    if request.method == 'POST':
        f = request.form; act = f.get('action', '')
        if act == 'classes':
            uid = int(db.val("SELECT id FROM users WHERE username=? AND role='teacher'", [(f.get('teacher') or '').strip()]) or 0)
            if not uid:
                flash('No teacher has that username.', True)
            else:
                db.ex('DELETE FROM teacher_classes WHERE user_id=?', [uid])
                for pair in (f.get('classes') or '').split(','):
                    g, sub = [x.strip() for x in (pair + ':').split(':')][:2]
                    if g and sub:
                        db.ex('INSERT IGNORE INTO teacher_classes VALUES(?,?,?)', [uid, g, sub])
                flash('Classes saved.')
        elif act == 'delete':
            uid = int(f.get('id') or 0)
            if uid == user()['id']: flash('You cannot delete your own account.')
            else: db.ex('DELETE FROM users WHERE id=?', [uid]); flash('User deleted.')
        elif act == 'setpass':
            pw = f.get('password') or ''
            if len(pw) < 8:
                flash('Password must be at least 8 characters.', True)
            else:
                db.ex('UPDATE users SET password_hash=? WHERE username=?', [hash_password(pw), (f.get('target') or '').strip()])
                db.ex('DELETE FROM password_resets WHERE username=?', [(f.get('target') or '').strip()])
                audit('password set by admin for %s' % (f.get('target') or '?'))
                flash('Password updated.')
        elif act == 'setemail':
            mail = (f.get('email') or '').strip()[:160]
            if mail and not valid_email(mail):
                flash('That does not look like a valid email address.', True)
            else:
                target = (f.get('target') or '').strip()
                db.ex('INSERT INTO user_contacts(username,email) VALUES(?,?) ON DUPLICATE KEY UPDATE email=?', [target, mail, mail])
                flash('Reset email saved for %s.' % target)
        elif act == '2fa_off':
            target = (f.get('target') or '').strip()
            db.ex('DELETE FROM user_2fa WHERE username=?', [target])
            audit('2FA disabled for %s' % target)
            flash('Two-factor sign-in was turned off for %s.' % target)
        elif act in ('', 'add'):
            name = (f.get('username') or '').strip(); pw = f.get('password') or ''
            role = f.get('role') if (f.get('role') == 'admin' or f.get('role') in role_list()) else 'staff'
            if not re.fullmatch(r'[A-Za-z0-9_.-]{3,40}', name): flash('Username: 3 to 40 letters, numbers, dots, dashes or underscores.')
            elif len(pw) < 8: flash('Password must be at least 8 characters.')
            else:
                try:
                    db.ex('INSERT INTO users(username,password_hash,role) VALUES(?,?,?)', [name, hash_password(pw), role]); flash('User added.')
                except db.IntegrityError:
                    flash('That username already exists.')
        return redirect('/users')
    roles = dict(role_list()); roles['admin'] = 'Admin'
    users = db.q('SELECT id,username,role,created_at FROM users ORDER BY username')
    contacts = {r['username']: r['email'] for r in db.q('SELECT username,email FROM user_contacts')}
    tfa = {r['username'] for r in db.q('SELECT username FROM user_2fa WHERE enabled=1')}
    return render('users.html', 'Users', 'users.php', users=users, roles=roles, contacts=contacts, tfa=tfa)


@page('roles.php')
def roles():
    rl = role_list()
    if request.method == 'POST':
        f = request.form; act = f.get('action', ''); slug = f.get('role', '')
        if act == 'add':
            label = (f.get('label') or '').strip()
            slug = re.sub(r'[^a-z0-9]+', '_', label.lower()).strip('_')[:30]
            if slug == '' or slug == 'admin' or slug in rl:
                flash('Use a new name with English letters or numbers.', True); return redirect('/roles')
            db.ex('DELETE FROM role_pages WHERE role=?', [slug])
            db.ex('INSERT INTO roles(slug,label,home) VALUES(?,?,?)', [slug, label[:60], 'features.php']); flash('Role added. Now tick its menus.')
        elif slug not in rl:
            return redirect('/roles')
        elif act == 'delete':
            if slug == 'staff' or db.val('SELECT COUNT(*) FROM users WHERE role=?', [slug]):
                flash('Move its users to another role first. Other staff cannot be deleted.', True); return redirect('/roles?role=' + slug)
            db.ex('DELETE FROM role_pages WHERE role=?', [slug]); db.ex('DELETE FROM roles WHERE slug=?', [slug]); flash('Role deleted.'); return redirect('/roles')
        else:
            valid = {}
            for items in menu_groups().values(): valid.update(items)
            pages = [p for p in f.getlist('pages') if p in valid and p not in ADMIN_LOCKED]
            home = f.get('home') if f.get('home') in pages else (pages[0] if pages else 'features.php')
            with db.tx():
                db.ex('DELETE FROM role_pages WHERE role=?', [slug])
                ro = set(f.getlist('viewonly'))
                for p in pages: db.ex('INSERT IGNORE INTO role_pages(role,page,can_edit) VALUES(?,?,?)', [slug, p, 0 if p in ro else 1])
                db.ex('UPDATE roles SET home=? WHERE slug=?', [home, slug])
            flash('Saved. It applies on the next page each user opens.')
        return redirect('/roles?role=' + slug)
    sel = request.args.get('role') if request.args.get('role') in rl else next(iter(rl))
    has = db.col('SELECT page FROM role_pages WHERE role=?', [sel])
    home = str(db.val('SELECT home FROM roles WHERE slug=?', [sel], ''))
    viewonly = db.col('SELECT page FROM role_pages WHERE role=? AND can_edit=0', [sel])
    subs = {}
    for menu, items in tree():
        for label, key in items:
            subs.setdefault(key, []).append(menu + ' › ' + label)
    groups = {}
    for menu, items in menu_groups().items():
        items = {k: v for k, v in items.items() if k not in ADMIN_LOCKED}
        if items: groups[menu] = items
    return render('roles.html', 'Roles and menus', 'roles.php', roles=rl, sel=sel, has=has, home=home, groups=groups, viewonly=viewonly, subs=subs)


@page('devices.php')
def devices():
    new_key = None
    if request.method == 'POST':
        f = request.form; act = f.get('action', ''); did = int(f.get('id') or 0)
        try:
            if act == 'add':
                name = (f.get('name') or '').strip()
                if not re.fullmatch(r'[A-Za-z0-9 _.-]{2,40}', name): raise ValueError('Name: 2 to 40 letters, numbers, spaces, dots, dashes.')
                kind = f.get('kind') if f.get('kind') in ('fingerprint', 'rfid', 'face', 'qr', 'other') else 'other'
                key = secrets.token_hex(24)
                db.ex('INSERT INTO devices(name,kind,key_hash) VALUES(?,?,?)', [name, kind, hashlib.sha256(key.encode()).hexdigest()])
                session['new_device_key'] = [name, key]; flash('Device added. Copy its key now: it is shown only once.')
            elif act == 'toggle': db.ex('UPDATE devices SET enabled=1-enabled WHERE id=?', [did]); flash('Device updated.')
            elif act == 'rekey':
                key = secrets.token_hex(24)
                db.ex('UPDATE devices SET key_hash=? WHERE id=?', [hashlib.sha256(key.encode()).hexdigest(), did])
                session['new_device_key'] = [str(db.val('SELECT name FROM devices WHERE id=?', [did], '')), key]; flash('New key created. The old key no longer works.')
            elif act == 'delete': db.ex('DELETE FROM devices WHERE id=?', [did]); flash('Device removed.')
        except db.IntegrityError: flash('A device with that name already exists.', True)
        except db.DBError: flash('Database error.', True)
        except ValueError as x: flash(str(x), True)
        # ---- v18: outgoing webhooks ----
        try:
            if act == 'add_hook':
                url = (f.get('url') or '').strip()
                if not re.match(r'^https?://[A-Za-z0-9._~:/?#@!$&\'()*+,;=%\[\]-]+$', url) or len(url) > 255:
                    raise ValueError('Enter a valid http(s) URL.')
                db.ex('INSERT INTO webhooks(url,event,secret,created_at) VALUES(?,?,?,?)',
                      [url, 'scan', secrets.token_hex(16), datetime.now().strftime('%Y-%m-%d %H:%M:%S')])
                flash('Webhook added. Every gate scan is now POSTed there as JSON (signed with HMAC-SHA256).')
            elif act == 'toggle_hook':
                db.ex('UPDATE webhooks SET active=1-active WHERE id=?', [int(f.get('hook') or 0)]); flash('Webhook updated.')
            elif act == 'delete_hook':
                db.ex('DELETE FROM webhooks WHERE id=?', [int(f.get('hook') or 0)]); flash('Webhook removed.')
        except db.DBError:
            flash('Database error (webhook).', True)
        except ValueError as x:
            flash(str(x), True)
        # ---- v18: API token management ----
        try:
            if act == 'add_token':
                label = (f.get('label') or '').strip()
                if not label: raise ValueError('Enter a label for the token (what it is used for).')
                scopes = ' '.join(s for s in (f.get('scopes') or 'read').split() if s in ('read', 'gate')) or 'read'
                raw = 'sg18_' + secrets.token_hex(24)
                db.ex('INSERT INTO api_tokens(token_hash,label,scopes) VALUES(?,?,?)',
                      [hashlib.sha256(raw.encode()).hexdigest(), label[:80], scopes])
                session['new_token'] = raw; flash('API token created. Copy it now — it is shown only once.')
            elif act == 'revoke_token':
                n = db.exn('UPDATE api_tokens SET revoked=1 WHERE id=?', [int(f.get('token') or 0)])
                flash('Token revoked.' if n else 'No such token.')
        except db.DBError:
            flash('Database error (token).', True)
        except ValueError as x:
            flash(str(x), True)
        return redirect('/devices')
    new_key = session.pop('new_device_key', None)
    new_token = session.pop('new_token', None)
    lst = db.q('SELECT * FROM devices ORDER BY name')
    from ..phpcompat import ts
    import time
    for d in lst:
        d['online'] = bool(d['last_seen']) and ts(d['last_seen']) > time.time() - 600
    try:
        hooks = db.q('SELECT * FROM webhooks ORDER BY id')
        tokens = db.q('SELECT id,label,scopes,created_at,last_used,last_ip,revoked FROM api_tokens ORDER BY id')
    except db.DBError:
        hooks = []; tokens = []
    base = ('https' if is_https() else 'http') + '://' + re.sub(r'[^A-Za-z0-9.:-]', '', request.host or 'your-school.example') + '/api/scan'
    return render('devices.html', 'Biometric and reader devices', 'devices.php', lst=lst, new_key=new_key, base=base,
                  hooks=hooks, tokens=tokens, new_token=new_token)


@page('security.php')
def security():
    me = user()['username']
    twofa = db.q1('SELECT * FROM user_2fa WHERE username=?', [me]) or {}
    twofa_on = bool(twofa.get('enabled'))
    setup_secret = ''
    if request.method == 'POST':
        from ..auth import new_totp_secret, verify_totp, otpauth_uri
        act = request.form.get('action', '')
        if not act:
            # Data only: restore into a database freshly created from schema.sql.
            def gen():
                yield 'SET NAMES utf8mb4;\nSET FOREIGN_KEY_CHECKS=0;\n'
                for t in db.col('SHOW TABLES'):
                    yield 'DELETE FROM `%s`;\n' % t
                    for row in db.q('SELECT * FROM `%s`' % t):
                        vals = ','.join('NULL' if v is None else "'" + str(v).replace('\\', '\\\\').replace("'", "\\'").replace('\n', '\\n').replace('\r', '\\r').replace('\x00', '\\0') + "'" for v in row.values())
                        yield 'INSERT INTO `%s` (`%s`) VALUES (%s);\n' % (t, '`,`'.join(row.keys()), vals)
                yield 'SET FOREIGN_KEY_CHECKS=1;\n'
            r = Response(gen(), mimetype='application/sql')
            r.headers['Cache-Control'] = 'no-store'
            r.headers['Content-Disposition'] = 'attachment; filename="school-gate-%s.sql"' % datetime.now().strftime('%Y-%m-%d-%H%M')
            return r
        if act == '2fa_start':
            secret = new_totp_secret()
            db.ex('INSERT INTO user_2fa(username,secret,enabled) VALUES(?,?,0) ON DUPLICATE KEY UPDATE secret=?, enabled=0',
                  [me, secret, secret])
            twofa = db.q1('SELECT * FROM user_2fa WHERE username=?', [me]) or {}
            setup_secret = twofa.get('secret', '')
        elif act == '2fa_confirm':
            secret = (twofa.get('secret') or '')
            if verify_totp(secret, request.form.get('code') or ''):
                db.ex('UPDATE user_2fa SET enabled=1, confirmed_at=NOW(), enabled_at=COALESCE(enabled_at,NOW()) WHERE username=?', [me])
                audit('2FA enabled'); flash('Two-factor sign-in is on. You will be asked for a code at every sign-in.')
                twofa_on = True
            else:
                flash('That code was wrong. Scan the secret again and try once more.', True)
                setup_secret = secret
        elif act == '2fa_disable':
            db.ex('DELETE FROM user_2fa WHERE username=?', [me])
            audit('2FA disabled'); flash('Two-factor sign-in is off for your account.')
            twofa_on = False
        return redirect('/security')
    otpauth = ''
    if setup_secret:
        otpauth = otpauth_uri(setup_secret, me, cfg('school_name'))
    lines = []
    p = os.path.join(C.STORAGE, 'audit.log')
    if os.path.isfile(p):
        with open(p, encoding='utf-8', errors='replace') as fh: lines = fh.read().splitlines()[-200:][::-1]
    rows = [(l.split('\t') + ['', '', '', ''])[:4] for l in lines]
    # v15: prefer the database audit trail (survives redeploys) when it has rows.
    try:
        db_rows = db.q('SELECT at, username, ip, action FROM audit_log ORDER BY id DESC LIMIT 200')
        if db_rows:
            rows = [(str(r['at']), r['username'], r['ip'], r['action']) for r in db_rows]
    except db.DBError:
        pass
    try:
        logins = db.q('SELECT at, username, ip, ok, ua FROM login_history ORDER BY id DESC LIMIT 20')
    except db.DBError:
        logins = []
    return render('security.html', 'Security', 'security.php', rows=rows, logins=logins,
                  twofa_on=twofa_on, setup_secret=setup_secret, otpauth=otpauth, me=me)


@page('settings.php')
def settings():
    if request.method == 'POST':
        f = request.form
        def t(k): return (f.get(k) or '').strip()
        try:
            a = f.get('action', '')
            if a == 'sms_test':
                to = normalize_phone(t('phone'))
                if not to: raise ValueError('Enter a phone number.')
                send_sms(to, 'Test from %s: SMS is working.' % cfg('school_name'))
                p = cfg('sms')['provider']
                flash("Test mode: the SMS to %s was only written to storage/messages.log. Choose a real provider and save." % to if p == 'log'
                      else 'SMS accepted by %s for %s. It should arrive in a few seconds.' % (p, to))
            elif a == 'email_test':
                to = t('email')
                send_email(to, 'This is a test email from %s. Email is working.' % cfg('school_name'), 'Test email')
                m = cfg('email')['mode']
                flash("Test mode: the email to %s was only written to storage/messages.log. Choose SMTP and save." % to if m == 'log'
                      else 'Email sent to %s using %s. Check the inbox and the spam folder.' % (to, m))
            elif a == 'net_test':
                m = cfg('email')
                rows = net_diag(m['smtp_host'] or 'smtp.gmail.com', int(m['smtp_port']))
                rows.append(https_diag('https://api.afromessage.com'))
                session['diag'] = rows
            elif a == 'save_sms':
                prov = t('provider')
                if prov not in ('log', 'afromessage', 'africastalking', 'twilio'): raise ValueError('Choose an SMS provider.')
                p = {'provider': prov, 'afromessage_sender': t('afromessage_sender'), 'afromessage_identifier': t('afromessage_identifier'),
                     'at_username': t('at_username'), 'at_sender': t('at_sender'), 'twilio_sid': t('twilio_sid'), 'twilio_from': t('twilio_from')}
                for k in ('afromessage_token', 'at_api_key', 'twilio_token'):
                    if t(k): p[k] = t(k)
                need = {'afromessage': 'afromessage_token', 'africastalking': 'at_api_key', 'twilio': 'twilio_token'}
                merged = dict(cfg('sms')); merged.update(p)
                if prov in need and not str(merged.get(need[prov], '')).strip(): raise ValueError('Enter the key or token for %s before saving.' % prov)
                save_settings({'sms': p}); flash('SMS settings saved. Send a test SMS below.')
            elif a == 'save_email':
                mode = t('mode')
                if mode not in ('log', 'smtp', 'mail'): raise ValueError('Choose an email mode.')
                frm = t('from')
                if not valid_email(frm): raise ValueError('Enter a valid From email address.')
                try: port = int(t('smtp_port'))
                except ValueError: port = 0
                if port < 1 or port > 65535: raise ValueError('Enter a valid SMTP port, for example 587.')
                sec = t('smtp_secure') if t('smtp_secure') in ('tls', 'ssl', 'none') else 'tls'
                if port == 465: sec = 'ssl'
                elif port == 587: sec = 'tls'
                p = {'mode': mode, 'from': frm, 'from_name': t('from_name') or cfg('school_name'), 'smtp_host': t('smtp_host'), 'smtp_port': port, 'smtp_secure': sec, 'smtp_user': t('smtp_user')}
                if t('smtp_pass'): p['smtp_pass'] = t('smtp_pass').replace(' ', '') if 'gmail' in p['smtp_host'].lower() else t('smtp_pass')
                if mode == 'smtp' and p['smtp_host'] == '': raise ValueError('Enter the SMTP host.')
                save_settings({'email': p}); flash('Email settings saved. Send a test email below.')
            elif a == 'save_reports':
                # v19: daily digest recipients (the cron job `manage.py cron-reports` emails them)
                emails = ', '.join(x.strip() for x in t('digest_emails').replace(';', ',').split(',') if x.strip())
                for e in emails.split(','):
                    if e and not valid_email(e): raise ValueError('%r is not a valid email address.' % e)
                save_settings({'reports': {'emails': emails, 'enabled': bool(f.get('digest_enabled'))}})
                flash('Scheduled reports saved. Add the cron job `python manage.py cron-reports` (see README).')
            elif a == 'send_digest_now':
                from ..reporting import send_digest
                flash(send_digest())
            elif a == 'gen_key':
                save_settings({'device_key': secrets.token_hex(24)}); flash('New device key saved. Put it in every reader that calls the API.')
            elif a == 'save_general':
                force = bool(f.get('force_https'))
                if force and not is_https(): raise ValueError('Open this page with https:// first, then turn on Force HTTPS. If https:// does not open, ask your hosting provider for an SSL certificate (many give one free).')
                name = t('school_name')
                if not name: raise ValueError('Enter the school name.')
                save_settings({'force_https': force, 'school_name': name}); flash('General settings saved.')
            elif a == 'upload_logo':
                # v18: school logo for the header and sign-in page (PNG/JPG/WebP up to 300 KB)
                lf = request.files.get('logo')
                if lf is None or not lf.filename:
                    raise ValueError('Choose a logo file first.')
                data = lf.read()
                if len(data) > 300 * 1024: raise ValueError('The logo must be under 300 KB.')
                _sigs = {b'\x89PNG\r\n\x1a\n': 'png', b'\xff\xd8\xff': 'jpg'}
                sig = next((e for s, e in _sigs.items() if data.startswith(s)), None)
                if sig is None and not (data[:4] == b'RIFF' and data[8:12] == b'WEBP'):
                    raise ValueError('The logo must be a PNG, JPG or WebP image.')
                ext = sig or 'webp'
                with open(os.path.join(C.STORAGE, 'logo.' + ext), 'wb') as fh:
                    fh.write(data)
                for old_e in ('png', 'jpg', 'webp'):
                    if old_e != ext:
                        try: os.remove(os.path.join(C.STORAGE, 'logo.' + old_e))
                        except OSError: pass
                flash('Logo saved. It now appears in the header and on the sign-in page.')
            elif a == 'remove_logo':
                for e in ('png', 'jpg', 'webp'):
                    try: os.remove(os.path.join(C.STORAGE, 'logo.' + e))
                    except OSError: pass
                flash('Logo removed.')
            elif a == 'rollover':
                # v18: new school year — one confirmation click does three things:
                # 1) everybody goes home (is_inside=0), 2) numeric grades move up one year,
                # 3) the grade named in "graduate" becomes inactive (they left the school).
                graduate = t('graduate')
                moved = 0; left = 0
                with db.tx():
                    db.ex('UPDATE students SET is_inside=0')
                    for r in db.q("SELECT id, grade FROM students WHERE active=1 AND grade REGEXP '[0-9]'"):
                        m = re.search(r'(.*?)([0-9]+)(.*)', r['grade'])
                        if m:
                            db.ex('UPDATE students SET grade=? WHERE id=?', [m.group(1) + str(int(m.group(2)) + 1) + m.group(3), r['id']])
                            moved += 1
                    if graduate:
                        left = db.exn("UPDATE students SET active=0 WHERE active=1 AND grade=?", [graduate])
                from ..web import audit as _audit
                _audit('school-year rollover: %d grades moved, %d graduated' % (moved, left))
                flash('New school year started: %d student(s) moved to the next grade, %d marked as graduated. Everyone is signed out of the campus.' % (moved, left))
        except Exception as ex:
            flash('Failed: %s' % ex, True)
        return redirect('/settings')
    import sys
    sms = cfg('sms'); mail = cfg('email')
    old = int(db.val("SELECT COUNT(*) FROM notifications WHERE status='pending' AND created_at < ?", [datetime.fromtimestamp(__import__('time').time() - 600).strftime('%Y-%m-%d %H:%M:%S')]) or 0)
    def writable(p): return os.access(p, os.W_OK)
    https = is_https()
    checks = [
        ['Python 3.9 or newer', sys.version_info >= (3, 9), '%d.%d.%d' % sys.version_info[:3]],
        ['Database connection (PyMySQL)', True, 'connected'],
        ['Trusted CA certificates found (SMS and SMTP TLS)', ca_bundle() is not None or bool(os.environ.get('SSL_CERT_FILE')), ('Using ' + os.path.basename(ca_bundle())) if ca_bundle() else ''],
        ['uploads/ is writable', writable(C.UPLOADS), ''],
        ['storage/ is writable', writable(C.STORAGE), ''],
        ['HTTPS (camera and NFC need it)', https, ('Force HTTPS is on' if cfg('force_https') else 'Tip: turn on Force HTTPS below') if https else 'Get an SSL certificate, open this page with https://, then turn on Force HTTPS below'],
        ['device_key was changed', device_key_ok(), '' if device_key_ok() else 'Press "Generate new key" below'],
        ['SMS is real (not log mode)', sms['provider'] != 'log', 'provider: ' + sms['provider'] + (' (fill the SMS form below)' if sms['provider'] == 'log' else '')],
        ['Email is real (not log mode)', mail['mode'] != 'log', 'mode: ' + mail['mode'] + (' (fill the Email form below)' if mail['mode'] == 'log' else '')],
        ['Retry job is running (no message waiting over 10 min)', old == 0, ('%d waiting. Add the cron job from the README.' % old) if old else ''],
    ]
    def has(v): return 'saved (leave empty to keep)' if v != '' else 'not set'
    diag = session.pop('diag', None)
    has_logo = any(os.path.isfile(os.path.join(C.STORAGE, 'logo.' + e)) for e in ('png', 'jpg', 'webp'))
    grades = db.col("SELECT DISTINCT grade FROM students WHERE active=1 AND grade<>'' ORDER BY grade")
    rep = cfg('reports') or {}
    return render('settings.html', 'Settings and tests', 'settings.php', checks=checks, sms=sms, mail=mail, has=has, diag=diag,
                  device_key_ok=device_key_ok(), has_logo=has_logo, grades=grades, rep=rep)
