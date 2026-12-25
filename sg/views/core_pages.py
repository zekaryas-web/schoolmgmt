"""Sign-in, dashboard, gate, scan API, attendance, messages, features, static helpers."""
import base64, io, os, re, time
from datetime import datetime, timedelta
from flask import request, redirect, session, jsonify, Response, send_from_directory, abort, make_response

from ..web import (app, page, render, user, csrf, csrf_ok, flash, audit, login_attempts, verify_password, hash_password, csv_response, MODULES, can_open, can_edit)
from .. import cfg as C, db
from ..cfg import cfg, device_key_ok
from ..scan import process_scan, resolve_code
from ..messaging import send_pending, send_pending_background
from ..phpcompat import today, days_ago, php_date, now_s


# ---------------- sign in / out ----------------
@app.route('/login', methods=['GET', 'POST'])
def login():
    def _next():
        """v15: return the user to the page they first asked for (site-relative only)."""
        n = request.args.get('next') or request.form.get('next') or ''
        return n if n.startswith('/') and not n.startswith('//') and n not in ('/login', '/logout') else '/'
    if user():
        return redirect(_next())
    err = ''
    need2fa = False; preuser = session.get('pre_2fa')
    if request.method == 'POST':
        from ..auth import verify_totp
        step = request.form.get('step', '')
        if step == 'totp' and preuser:
            # second sign-in step: the six-digit code from the authenticator app
            t = db.q1('SELECT secret FROM user_2fa WHERE username=? AND enabled=1', [preuser])
            u = db.q1('SELECT * FROM users WHERE username=?', [preuser])
            if t and u and verify_totp(t['secret'], request.form.get('code') or ''):
                login_attempts(preuser.lower() + '|' + (request.remote_addr or ''), False)
                audit('signed in (2FA)', preuser.lower()); _login_history(preuser, True)
                session.pop('pre_2fa', None)
                session['user'] = {'id': int(u['id']), 'username': u['username'], 'role': u['role']}
                return redirect(_next())
            err = 'Wrong or expired code. Enter the current code from your authenticator app.'
            need2fa = True
        else:
            session.pop('pre_2fa', None)
            name_raw = (request.form.get('username') or '').strip()
            u = db.q1('SELECT * FROM users WHERE username=?', [name_raw])
            name = name_raw.lower(); key = name + '|' + (request.remote_addr or '')
            if login_attempts(key) >= 5:
                err = 'Too many attempts. Wait 15 minutes and try again.'
            elif u and verify_password(request.form.get('password') or '', u['password_hash']):
                login_attempts(key, False)
                if db.q1('SELECT 1 FROM user_2fa WHERE username=? AND enabled=1', [u['username']]):
                    session['pre_2fa'] = u['username']        # password ok, code still needed
                    return render('login.html', title='Sign in', err='', need2fa=True, preuser=u['username'])
                audit('signed in', name); _login_history(name_raw, True)
                session.clear()
                session['user'] = {'id': int(u['id']), 'username': u['username'], 'role': u['role']}
                return redirect(_next())
            else:
                login_attempts(key, True); audit('failed sign-in', name); _login_history(name_raw, False); time.sleep(1); err = 'Wrong username or password.'
    if session.get('pre_2fa'):
        need2fa = True; preuser = session['pre_2fa']
    return render('login.html', title='Sign in', err=err, need2fa=need2fa, preuser=preuser)


def _login_history(username, ok):
    """v13: keep a small sign-in history for the Security page / audits. Never breaks sign-in."""
    try:
        db.ex('INSERT INTO login_history(username, ip, ok, ua) VALUES(?,?,?,?)',
              [username[:60], request.remote_addr or '', 1 if ok else 0, (request.headers.get('User-Agent', '') or '')[:200]])
    except Exception:
        pass


@app.route('/logout')
def logout():
    session.clear()
    return redirect('/login')


# ---------------- forgot / reset password (v14) ----------------
@app.route('/forgot', methods=['GET', 'POST'])
def forgot():
    """Staff password reset: enter the username, a single-use link valid 30 minutes is emailed."""
    err = ''; sent = False; test_link = ''
    if request.method == 'POST':
        from ..auth import create_reset_token, RESET_TTL_MINUTES
        from ..messaging import send_email
        from flask import request as _rq
        name = (request.form.get('username') or '').strip()
        try:
            u = db.q1('SELECT * FROM users WHERE username=?', [name]) if name else None
            if not u:
                err = 'No account with that username.'
            else:
                contact = db.q1('SELECT email FROM user_contacts WHERE username=?', [u['username']])
                email = (contact or {}).get('email', '')
                if not email:
                    err = 'No email is on file for this account. Ask an admin to set one on the Users page, or to reset the password there.'
                else:
                    raw = create_reset_token(u['username'])
                    link = _rq.host_url.rstrip('/') + '/reset?t=' + raw
                    body = ('Hello %s,\n\nSomeone (hopefully you) asked to reset the password of your %s account.\n'
                            'Open this link within %d minutes to choose a new password. The link works once:\n\n%s\n\n'
                            'If you did not ask for this, ignore this message.') % (u['username'], cfg('school_name'), RESET_TTL_MINUTES, link)
                    send_email(email, body, 'Password reset – ' + cfg('school_name'))
                    sent = True
                    if (cfg('email') or {}).get('mode', 'log') == 'log':
                        test_link = link          # email mode "log" prints instead of sending
                    audit('password reset requested', who=u['username'])
        except Exception:
            app.logger.exception('password reset failed')
            err = 'Could not send the reset email. Ask an admin to reset the password on the Users page.'
    return render('forgot.html', title='Forgot password', err=err, sent=sent, test_link=test_link)


@app.route('/reset', methods=['GET', 'POST'])
def reset():
    from ..auth import reset_token_user, consume_reset_token
    tok = request.args.get('t', '') or request.form.get('t', '')
    err = ''; done = False
    username = reset_token_user(tok)
    if request.method == 'POST':
        pw = request.form.get('password') or ''; pw2 = request.form.get('password2') or ''
        if not username:
            err = 'This link is invalid or has expired. Request a new one.'
        elif len(pw) < 8:
            err = 'Password must be at least 8 characters.'
        elif pw != pw2:
            err = 'The two passwords do not match.'
        else:
            db.ex('UPDATE users SET password_hash=? WHERE username=?', [hash_password(pw), username])
            consume_reset_token(tok)
            session.pop('pre_2fa', None)
            audit('password reset completed', who=username)
            done = True
    return render('reset.html', title='Choose a new password', err=err, done=done, tok=tok, ok=bool(username))


# ---------------- dashboard ----------------
@page('index.php', methods=('GET',))
def index():
    is_admin = user()['role'] == 'admin'
    td = today(); start = td + ' 00:00:00'
    total = int(db.val('SELECT COUNT(*) FROM students WHERE active=1') or 0)
    inside = int(db.val('SELECT COUNT(*) FROM students WHERE active=1 AND is_inside=1') or 0)
    arrived = int(db.val("SELECT COUNT(DISTINCT a.student_id) FROM attendance a JOIN students s ON s.id=a.student_id WHERE s.active=1 AND a.event_type='in' AND a.scanned_at>=?", [start]) or 0)
    leave_today = int(db.val("SELECT COUNT(DISTINCT l.student_id) FROM leaves l JOIN students s ON s.id=l.student_id WHERE s.active=1 AND ? BETWEEN l.from_date AND l.to_date AND NOT EXISTS (SELECT 1 FROM attendance a WHERE a.student_id=s.id AND a.event_type='in' AND a.scanned_at>=?)", [td, start]) or 0)
    absent = max(0, total - arrived - leave_today)
    pend = int(db.val("SELECT COUNT(*) FROM notifications WHERE status='pending'") or 0)
    fail = int(db.val("SELECT COUNT(*) FROM notifications WHERE status='failed'") or 0)
    reqs = int(db.val("SELECT COUNT(*) FROM leave_requests WHERE status='pending'") or 0)
    owed = float(db.val('SELECT COALESCE((SELECT SUM(amount) FROM fee_invoices),0) - COALESCE((SELECT SUM(amount) FROM fee_payments),0)') or 0) if is_admin else 0
    recent = db.q('SELECT a.scanned_at,a.event_type,s.full_name,s.code FROM attendance a JOIN students s ON s.id=a.student_id ORDER BY a.id DESC LIMIT 12')
    trend = {}
    for i in range(6, -1, -1):
        trend[days_ago(i)] = 0
    for r in db.q("SELECT DATE(scanned_at) d, COUNT(DISTINCT student_id) n FROM attendance WHERE event_type='in' AND scanned_at>=? GROUP BY DATE(scanned_at)", [days_ago(6) + ' 00:00:00']):
        if r['d'] in trend: trend[r['d']] = int(r['n'])
    peak = max(1, total, max(trend.values()))
    by_grade = db.q("SELECT IF(s.grade='','(no grade)',s.grade) g, COUNT(*) total, SUM(EXISTS (SELECT 1 FROM attendance a WHERE a.student_id=s.id AND a.event_type='in' AND a.scanned_at>=?)) arrived FROM students s WHERE s.active=1 GROUP BY IF(s.grade='','(no grade)',s.grade) ORDER BY g", [start])
    missing = db.q("SELECT s.full_name, s.grade, s.id FROM students s WHERE s.active=1 AND NOT EXISTS (SELECT 1 FROM attendance a WHERE a.student_id=s.id AND a.event_type='in' AND a.scanned_at>=?) AND NOT EXISTS (SELECT 1 FROM leaves l WHERE l.student_id=s.id AND ? BETWEEN l.from_date AND l.to_date) ORDER BY s.grade, s.full_name LIMIT 40", [start, td]) if arrived > 0 else []
    notices = db.q("SELECT title, body, created_at FROM notices WHERE audience IN ('all','staff') AND (expires_on IS NULL OR expires_on>=?) ORDER BY pinned DESC, id DESC LIMIT 3", [td])
    teachers = int(db.val("SELECT COUNT(*) FROM faculty WHERE status='Active'") or 0)
    revenue = float(db.val('SELECT COALESCE(SUM(amount),0) FROM fee_payments') or 0)
    return render('index.html', 'Dashboard', 'index.php', is_admin=is_admin, teachers=teachers, revenue=revenue, total=total, inside=inside, arrived=arrived, leave_today=leave_today, absent=absent,
                  pend=pend, fail=fail, reqs=reqs, owed=owed, recent=recent, trend=trend, peak=peak, by_grade=by_grade, missing=missing, notices=notices)


# ---------------- gate ----------------
@page('gate.php', methods=('GET',))
def gate():
    return render('gate.html', 'Gate scanner', 'gate.php')


def _jout(d, code=200):
    r = jsonify(d); r.status_code = code; return r


@app.route('/api/scan', methods=['POST'])
def api_scan():
    inp = request.get_json(silent=True) or request.form.to_dict() or {}
    action = inp.get('action') or 'record'
    code = str(inp.get('code') or '').strip()
    key = request.headers.get('X-Device-Key', '')
    import secrets as _s
    by_device = bool(key) and device_key_ok() and _s.compare_digest(str(cfg('device_key')), key)
    dev_name = ''
    if not by_device and key:    # a reader registered on the Devices page, with its own key
        try:
            import hashlib
            row = db.q1('SELECT id,name FROM devices WHERE key_hash=? AND enabled=1', [hashlib.sha256(key.encode()).hexdigest()])
            if row:
                by_device = True; dev_name = str(row['name'])
                db.ex('UPDATE devices SET last_seen=?,last_ip=? WHERE id=?', [datetime.now().strftime('%Y-%m-%d %H:%M:%S'), (request.remote_addr or '')[:45], row['id']])
        except db.DBError:
            pass
    u = user()
    if not by_device:
        if not u: return _jout({'ok': False, 'error': 'Not signed in. Reload the page.'}, 401)
        if not csrf_ok(request.headers.get('X-CSRF-Token', '')): return _jout({'ok': False, 'error': 'Session expired. Reload the page.'}, 419)
        if (inp.get('action') or 'record') != 'lookup' and not any(can_open(p) and can_edit(p) for p in ('gate.php', 'face.php')):
            return _jout({'ok': False, 'error': 'Your role cannot record scans.'}, 403)
    if code == '':
        return _jout({'ok': False, 'error': 'No code received.'}, 400)
    try:
        if action == 'lookup':
            s = db.q1('SELECT code,full_name,grade,photo,is_inside FROM students WHERE code=? AND active=1', [resolve_code(code)])
            if not s: return _jout({'ok': False, 'error': 'Unknown or inactive student ID.'}, 404)
            return _jout({'ok': True, 'code': s['code'], 'name': s['full_name'], 'grade': s['grade'], 'photo': ('uploads/' + s['photo']) if s['photo'] else None, 'inside': bool(s['is_inside'])})
        device = (dev_name or str(inp.get('device') or 'reader')) if by_device else 'gate'
        at = None
        try:
            if inp.get('at') is not None and str(inp['at']).lstrip('-').isdigit():
                t = int(inp['at']); now = int(time.time())
                if now - 172800 < t <= now + 60: at = min(t, now)
        except ValueError:
            pass
        res = process_scan(code, device, u['id'] if u else None, False, at)
        if res['ok']:
            aid = int(res.pop('attendance_id'))
            shot = str(inp.get('photo') or '')
            if not by_device and len(shot) < 400000 and shot.startswith('data:image/jpeg;base64,'):
                try:
                    jpg = base64.b64decode(shot[23:], validate=True)
                    d = os.path.join(C.STORAGE, 'snaps')
                    if jpg[:2] == b'\xff\xd8':
                        os.makedirs(d, mode=0o700, exist_ok=True)
                        for old in os.listdir(d):         # kept for 2 days so failed emails can be retried
                            p = os.path.join(d, old)
                            if old.endswith('.jpg') and os.path.getmtime(p) < time.time() - 172800:
                                try: os.unlink(p)
                                except OSError: pass
                        with open(os.path.join(d, '%d.jpg' % aid), 'wb') as fh: fh.write(jpg)
                except (ValueError, OSError):
                    pass
            send_pending_background(aid)      # answer the gate right away, then send in the background
            return _jout(res)
        return _jout(res, 200 if res.get('duplicate') else 404)
    except Exception:
        app.logger.exception('scan failed')
        return _jout({'ok': False, 'error': 'Server error. Check the database connection.'}, 500)


# ---------------- attendance ----------------
@page('attendance.php', methods=('GET',))
def attendance():
    import re
    frm = request.args.get('from') or today(); to = request.args.get('to') or today()
    q = (request.args.get('q') or '').strip(); ev = request.args.get('event') or ''
    if not re.fullmatch(r'\d{4}-\d{2}-\d{2}', frm): frm = today()
    if not re.fullmatch(r'\d{4}-\d{2}-\d{2}', to): to = today()
    sql = 'SELECT a.scanned_at,a.event_type,a.device,s.full_name,s.code,s.grade FROM attendance a JOIN students s ON s.id=a.student_id WHERE a.scanned_at BETWEEN ? AND ?'
    p = [frm + ' 00:00:00', to + ' 23:59:59']
    if q: sql += ' AND (s.full_name LIKE ? OR s.code LIKE ?)'; p += ['%' + q + '%'] * 2
    if ev in ('in', 'out'): sql += ' AND a.event_type=?'; p.append(ev)
    rows = db.q(sql + ' ORDER BY a.id DESC LIMIT 5000', p)
    if 'csv' in request.args:
        return csv_response('attendance_%s_%s.csv' % (frm, to), ['Time', 'Student', 'ID', 'Grade', 'Event', 'Device'],
                            [[r['scanned_at'], r['full_name'], r['code'], r['grade'], r['event_type'], r['device']] for r in rows])
    if 'xlsx' in request.args:
        try:
            from openpyxl import Workbook
        except ImportError:
            flash('Excel export needs the openpyxl package (pip install openpyxl). The CSV export works without it.', True)
            return redirect('/attendance?from=%s&to=%s&q=%s&event=%s' % (frm, to, q, ev))
        wb = Workbook(); ws = wb.active; ws.title = 'Attendance'
        ws.append(['Time', 'Student', 'ID', 'Grade', 'Event', 'Device'])
        for r in rows:
            ws.append([r['scanned_at'], r['full_name'], r['code'], r['grade'], 'in' if r['event_type'] == 'in' else 'out', r['device']])
        for col, w in zip('ABCDEF', (20, 28, 14, 12, 7, 14)):
            ws.column_dimensions[col].width = w
        buf = io.BytesIO(); wb.save(buf)
        r = Response(buf.getvalue(), mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
        r.headers['Content-Disposition'] = 'attachment; filename="attendance_%s_%s.xlsx"' % (frm, to)
        return r
    return render('attendance.html', 'Attendance', 'attendance.php', rows=rows, frm=frm, to=to, q=q, ev=ev)


# ---------------- messages to families ----------------
@page('notifications.php')
def notifications():
    if request.method == 'POST':
        act = request.form.get('action', '')
        if act == 'broadcast':
            """v16: send the same message to the families of one grade (or all)."""
            grade = (request.form.get('grade') or '').strip()
            text = (request.form.get('text') or '').strip()[:480]
            if not text:
                flash('Type the message first.', True); return redirect('/notifications')
            fams = db.q('SELECT g.phone, g.email, g.channel FROM guardians g JOIN students s ON s.id=g.student_id '
                        "WHERE s.active=1 AND (?='' OR s.grade=?) GROUP BY g.id", [grade, grade])
            n = 0
            for g in fams:
                for ch, to in (('sms', g['phone']), ('email', g['email'])):
                    if not to or g['channel'] not in (ch, 'both'):
                        continue
                    db.ex("INSERT INTO notifications(attendance_id,guardian_id,channel,destination,message,status,created_at) "
                          "VALUES(NULL,NULL,?,?,?,'pending',?)", [ch, to[:160], text[:500], now_s()])
                    n += 1
            sent = send_pending(None, 100)
            audit('broadcast to grade=%s (%d recipients)' % (grade or 'all', n))
            flash('Broadcast queued to %d contact(s); %d went out right away, the rest retry automatically.' % (n, sent))
            return redirect('/notifications')
        db.ex("UPDATE notifications SET status='pending',attempts=0 WHERE status='failed'")
        n = send_pending(None, 100); flash('Retried failed messages. %d sent.' % n)
        return redirect('/notifications')
    status = request.args.get('status') or ''
    where = 'WHERE n.status=?' if status in ('pending', 'sent', 'failed') else ''
    rows = db.q('SELECT n.*, COALESCE(s.full_name, "(broadcast)") full_name FROM notifications n '
                'LEFT JOIN attendance a ON a.id=n.attendance_id LEFT JOIN students s ON s.id=a.student_id %s '
                'ORDER BY n.id DESC LIMIT 200' % where, [status] if where else [])
    grades = db.col("SELECT DISTINCT grade FROM students WHERE active=1 AND grade<>'' ORDER BY grade")
    return render('notifications.html', 'Messages to families', 'notifications.php', rows=rows, status=status, grades=grades)


# ---------------- features list ----------------
@page('features.php', methods=('GET',))
def features():
    built = ['Attendance Management', 'Student Leave', 'Face Recognition Attendance', 'Student Management', 'Parent Portal', 'Biometric Attendance', 'Reporting', 'Dashboards',
             'Mobile Application', 'Fee Payment', 'Timetables', 'Gradebook', 'Examinations', 'Notice Board', 'Transport']
    partly = ['Classrooms and Facilities']
    for m in MODULES.values():
        built += m.get('features', [m['feature']]) if 'features' in m else [m['feature']]
        partly += m.get('partly', [])
    groups = {}
    for title, names in FEATURE_GROUPS.items():
        groups[title] = [(n, 'Built' if n in built else ('Partly' if n in partly else 'Not built')) for n in names.split('|')]
    return render('features.html', 'Features', 'features.php', groups=groups)


FEATURE_GROUPS = {
    'Student Success': 'Examinations|Course Management|Admissions|Faculty Management|Financial Management|Student Management',
    'Daily Operations': 'Classrooms and Facilities|Gradebook|Online Applications|Staff Timesheets|Timetables|Fee Payment|Attendance Management|Assignments|Student Leave',
    'Teaching and Learning': 'Learning Management|Quizzes and Assessment',
    'Strategic': 'Digital Library|KPI Dashboard|Dashboards|Reporting|OMR Scanning|Exam Anti-Cheating|No-Code Studio|E-Signature|Documents|Events|Thesis Management|Mobile Application|School Accounting|Biometric Attendance|Library|Approval Workflows|Convocation|Assignment Annotation|Face Recognition Attendance',
    'Finance and Administration': 'E-Commerce|Accounting|Purchasing|Expenses|CRM|Recruitment|Email Integration|Inventory|Asset Requests|Staff Appraisals|Email Marketing|Payroll|Sales',
    'Campus Operations': 'Transport|Parent Portal|Campus and Hostel|Placement|Canteen',
    'Engagement': 'Polls|Helpdesk|Community Forums|Transcripts|Grievances|Course Discussions|News Portal|Blog|Notice Board|Appointments|Surveys',
    'Integrations': 'Moodle|BigBlueButton|Zoom|WhatsApp|Social Media|Google Meet|Microsoft Teams',
}


# ---------------- files the browser asks for at the site root ----------------
@app.route('/uploads/<path:name>')
def uploads(name):
    if not user() and not session.get('parent'):
        abort(403)
    if not name.lower().endswith(('.jpg', '.png', '.webp')):
        abort(404)
    return send_from_directory(C.UPLOADS, name)


@app.route('/sw.js')
def sw():
    r = send_from_directory(os.path.join(C.ROOT, 'assets'), 'sw.js', mimetype='application/javascript')
    r.headers['Service-Worker-Allowed'] = '/'; r.headers['Cache-Control'] = 'no-cache'
    return r


@app.route('/manifest.webmanifest')
def manifest():
    return send_from_directory(os.path.join(C.ROOT, 'assets'), 'manifest.webmanifest', mimetype='application/manifest+json')


@app.route('/manifest-parent.webmanifest')
def manifest_parent():
    return send_from_directory(os.path.join(C.ROOT, 'assets'), 'manifest-parent.webmanifest', mimetype='application/manifest+json')


@app.route('/offline')
def offline():
    from flask import render_template
    return render_template('offline.html')


# ---------------- v18: logo + metrics ----------------
@app.route('/logo')
def logo():
    """The school logo uploaded on the Settings page (public, cached 1 day)."""
    import os as _os
    for e in ('png', 'jpg', 'webp'):
        p = _os.path.join(C.STORAGE, 'logo.' + e)
        if _os.path.isfile(p):
            r = send_from_directory(C.STORAGE, 'logo.' + e)
            r.headers['Cache-Control'] = 'public, max-age=86400'
            return r
    abort(404)


@app.route('/metrics')
def metrics():
    """Prometheus-style metrics for monitoring (admin session or device key)."""
    key = request.headers.get('X-Device-Key', '')
    import secrets as _s
    ok = user() and user()['role'] == 'admin'
    if not ok and key and device_key_ok() and _s.compare_digest(str(cfg('device_key')), key):
        ok = True
    if not ok:
        abort(403)
    def esc(v):
        import re as _re
        return _re.sub(r'[^A-Za-z0-9]', '_', str(v))
    L = ['# HELP schoolgate_up 1 when the app is running', '# TYPE schoolgate_up gauge', 'schoolgate_up 1']
    def g(name, help_, val):
        L.append('# HELP %s %s' % (name, help_)); L.append('# TYPE %s gauge' % name); L.append('%s %s' % (name, val))
    try:
        g('schoolgate_students_active', 'Active students', db.val('SELECT COUNT(*) FROM students WHERE active=1') or 0)
        g('schoolgate_students_inside', 'Students currently inside campus', db.val('SELECT COUNT(*) FROM students WHERE is_inside=1 AND active=1') or 0)
        g('schoolgate_scans_today', 'Gate scans today', db.val("SELECT COUNT(*) FROM attendance WHERE DATE(scanned_at)=CURDATE()") or 0)
        g('schoolgate_messages_pending', 'Messages waiting to be sent', db.val("SELECT COUNT(*) FROM notifications WHERE status='pending'") or 0)
        g('schoolgate_messages_failed', 'Messages that failed', db.val("SELECT COUNT(*) FROM notifications WHERE status='failed'") or 0)
        g('schoolgate_fees_outstanding', 'Outstanding fees', round(float(db.val('SELECT COALESCE((SELECT SUM(amount) FROM fee_invoices),0) - COALESCE((SELECT SUM(amount) FROM fee_payments),0)') or 0), 2))
        for r in db.q("SELECT event_type, COUNT(*) n FROM attendance WHERE DATE(scanned_at)=CURDATE() GROUP BY event_type"):
            L.append('schoolgate_scans_by_direction{direction="%s"} %s' % (r['event_type'], r['n']))
        for r in db.q("SELECT device, COUNT(*) n FROM attendance WHERE DATE(scanned_at)=CURDATE() GROUP BY device"):
            L.append('schoolgate_scans_by_device{device="%s"} %s' % (esc(r['device']), r['n']))
    except Exception:
        L.append('schoolgate_database_up 0')
    else:
        L.append('schoolgate_database_up 1')
    return Response('\n'.join(L) + '\n', mimetype='text/plain; version=0.0.4')


# ---------------- v16: QR codes, live gate feed ----------------
@app.route('/qr/<code>.svg')
def qr(code):
    """Printable QR code of one student ID (SVG, on demand, no storage needed)."""
    if not user() and not session.get('parent'):
        abort(403)
    code = code.strip().upper()
    if not re.match(r'^[A-Z0-9-]{3,40}$', code):
        abort(404)
    from ..qr import qr_svg
    svg = qr_svg(code)
    if not svg:
        return Response('<!-- QR library missing: pip install segno -->', 200, mimetype='image/svg+xml')
    r = Response(svg, mimetype='image/svg+xml')
    r.headers['Cache-Control'] = 'max-age=86400'
    return r


@app.route('/api/recent-scans')
def recent_scans():
    """Live gate feed: scans newer than ?after=<id>, plus today's counters.
    The Gate page polls this every few seconds, so every reader stays current."""
    if not user():
        return _jout({'ok': False, 'error': 'Not signed in.'}, 401)
    try:
        after = max(0, int(request.args.get('after', 0)))
    except ValueError:
        after = 0
    rows = db.q('SELECT a.id, a.scanned_at, a.event_type, a.device, s.full_name, s.code, s.grade '
                'FROM attendance a JOIN students s ON s.id=a.student_id WHERE a.id>? ORDER BY a.id DESC LIMIT 30', [after])
    start = today() + ' 00:00:00'
    inside = int(db.val('SELECT COUNT(*) FROM students WHERE is_inside=1 AND active=1') or 0)
    arrived = int(db.val("SELECT COUNT(DISTINCT student_id) FROM attendance WHERE event_type='in' AND scanned_at>=?", [start]) or 0)
    latest = int(db.val('SELECT COALESCE(MAX(id),0) FROM attendance') or 0)
    return _jout({'ok': True, 'inside': inside, 'arrived': arrived, 'latest': latest,
                  'data': [{'id': r['id'], 'at': r['scanned_at'], 'dir': r['event_type'],
                            'name': r['full_name'], 'code': r['code'], 'grade': r['grade'],
                            'device': r['device']} for r in rows]})


# Old bookmarks, printed QR links and card readers that still call the PHP address keep working.
@app.route('/<path:old>.php', methods=['GET', 'POST'])
def legacy_php(old):
    target = '/' if old == 'index' else '/' + old
    qs = request.query_string.decode()
    return redirect(target + ('?' + qs if qs else ''), 308)     # 308 keeps POST requests intact
