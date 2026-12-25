"""The Flask app, sign-in, roles and menus, CSRF, audit log and the helpers every page uses."""
import functools, hashlib, json, os, re, secrets, time
from filelock import FileLock
from datetime import datetime

import bcrypt
from flask import Flask, session, request, redirect, abort, g, render_template, flash as _flash, Response, make_response
from markupsafe import Markup, escape

from . import cfg as C, db
from .cfg import cfg
from .phpcompat import php_date, now_s, today

app = Flask(__name__, template_folder=os.path.join(C.ROOT, 'templates'), static_folder=os.path.join(C.ROOT, 'assets'), static_url_path='/assets')
app.config['MAX_CONTENT_LENGTH'] = 12 * 1024 * 1024
app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'
app.config['SESSION_COOKIE_NAME'] = 'sg_session'
from datetime import timedelta
app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(hours=8)   # sessions expire after 8 hours
app.json.sort_keys = False
from werkzeug.middleware.proxy_fix import ProxyFix
app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1)   # only the first proxy in front is trusted

C.apply_timezone()
os.makedirs(C.STORAGE, exist_ok=True); os.makedirs(C.UPLOADS, exist_ok=True)


def _secret():
    f = os.path.join(C.STORAGE, 'secret.key')
    if not os.path.isfile(f):
        with open(f, 'w') as fh: fh.write(secrets.token_hex(32))
        os.chmod(f, 0o600)
    return open(f).read().strip()


app.secret_key = _secret()
with open(os.path.join(os.path.dirname(__file__), 'modules.json'), encoding='utf-8') as _f:
    MODULES = json.load(_f)

# Only the built-in admin can ever open these, whatever is ticked.
ADMIN_LOCKED = ['users.php', 'roles.php', 'settings.php', 'security.php', 'devices.php']
# Pages that were admin-only in the PHP version (they called require_login(true)).
ADMIN_ONLY = {'accounts', 'admissions', 'appraisals', 'campaigns', 'devices', 'expenses', 'fees', 'payroll', 'purchasing', 'receipt',
              'recruitment', 'roles', 'rooms', 'sales', 'security', 'settings', 'studio', 'users'}


# ---------------- passwords ----------------
def hash_password(pw):
    return bcrypt.hashpw(pw.encode(), bcrypt.gensalt(10)).decode()


def verify_password(pw, h):
    """Accepts the $2y$ hashes the PHP version stored as well as new $2b$ ones."""
    try:
        if h.startswith('$2y$'):
            h = '$2b$' + h[4:]
        return bcrypt.checkpw(pw.encode(), h.encode())
    except (ValueError, TypeError):
        return False


# ---------------- session, CSRF, audit ----------------
def user():
    return session.get('user')


def csrf():
    if not session.get('csrf'):
        session['csrf'] = secrets.token_hex(32)
    return session['csrf']


def csrf_ok(token):
    return bool(token) and secrets.compare_digest(csrf(), str(token))


def flash(msg, err=False):
    session['flash'] = msg
    session['flash_err'] = bool(err)


def audit(what, who=None):
    def clean(v): return re.sub(r'[\t\r\n]', ' ', str(v))[:120]
    u = user()
    who2 = clean(who or (u['username'] if u else '-'))
    ip2 = clean(request.remote_addr or '')
    what2 = clean(what)
    line = '\t'.join([now_s(), who2, ip2, what2])
    try:
        os.makedirs(C.STORAGE, exist_ok=True)
        log_path = os.path.join(C.STORAGE, 'audit.log')
        with FileLock(log_path + '.lock'):
            with open(log_path, 'a', encoding='utf-8') as f:
                f.write(line + '\n')
    except OSError:
        pass
    # v15: mirror the audit trail into the database so it survives redeploys
    try:
        db.ex('INSERT INTO audit_log(at, username, ip, action) VALUES(?,?,?,?)', [now_s(), who2, ip2, what2])
    except Exception:
        pass                     # logging must never break a request


def login_attempts(key, failed=None):
    """5 wrong passwords from one address for one username blocks it for 15 minutes."""
    f = os.path.join(C.STORAGE, 'lockout.json')
    with FileLock(f + '.lock'):
        try:
            allr = json.load(open(f)) if os.path.isfile(f) else {}
        except ValueError:
            allr = {}
        now = time.time()
        allr = {k: v for k, v in allr.items() if v[1] > now - 900}
        if failed is True:
            allr[key] = [allr.get(key, [0, 0])[0] + 1, now]
        elif failed is False:
            allr.pop(key, None)
        with open(f, 'w') as fh: json.dump(allr, fh)
        return allr.get(key, [0])[0]


def is_https():
    proto = (request.headers.get('X-Forwarded-Proto') or '').split(',')[0].strip().lower()
    ssl = (request.headers.get('X-Forwarded-Ssl') or '').strip().lower()
    return bool(request.is_secure or proto == 'https' or ssl == 'on')


# ---------------- roles and menus ----------------
def menu_groups():
    """v23: sidebar organised along the 44-menu specification. Every module
    stem listed in MENU_LAYOUT moves into that main menu; anything not listed
    keeps the menu declared in modules.json, so no page can disappear."""
    fixed = {
        'Dashboard': {'index.php': 'Dashboard', 'insights.php': 'Insights', 'kpi.php': 'KPIs'},
        'Gate': {'gate.php': 'Gate'},
    }
    g_ = {}
    used = set()
    from .menu_spec import MENU_LAYOUT
    for name, stems in MENU_LAYOUT.items():
        d = g_.setdefault(name, {})
        for s in stems:
            key = s + '.php'
            used.add(s)
            if s in MODULES:
                d[key] = MODULES[s].get('label') or s.replace('_', ' ').title()
            elif key in PAGES:
                d[key] = {'students': 'Students', 'student': 'Student profile', 'cards': 'ID cards',
                          'face': 'Face attendance', 'attendance': 'Attendance', 'gate': 'Gate',
                          'reports': 'Reports', 'exams': 'Exams', 'timetable': 'Timetable',
                          'batches': 'Classes', 'fees': 'Fees', 'receipt': 'Receipts',
                          'transport': 'Transport', 'notices': 'Notices', 'notifications': 'Messages',
                          'leave': 'Leave', 'devices': 'Devices', 'users': 'Users', 'roles': 'Roles',
                          'settings': 'Settings', 'security': 'Security', 'parent': 'Parent portal',
                          'portal': 'Student portal', 'apply': 'Apply online', 'import': 'Import / export',
                          'menu_map': 'Menu map', 'index': 'Dashboard', 'insights': 'Insights',
                          'kpi': 'KPIs', 'analytics': 'Analytics', 'blog': 'Website'}.get(s, s.title())
    for stem, m in MODULES.items():
        if stem not in used:
            g_.setdefault(m['menu'], {})[stem + '.php'] = m['label']
    g_['Dashboard'].update(fixed['Dashboard'])
    g_['Attendance Management'].setdefault('gate.php', 'Gate')
    g_['Admin'] = {'devices.php': 'Devices', 'users.php': 'Users', 'roles.php': 'Roles',
                   'settings.php': 'Settings', 'security.php': 'Security', 'menu_map.php': 'Menu map'}
    return {k: dict(v) for k, v in g_.items() if v}


def top_menu_groups():
    """v24.1: Enterprise Master Menu — nest the 44 menus under the 15 top
    navigation groups of MENU_TOP_GROUPS. Pure reorganisation: every page
    keeps its route; anything not listed (e.g. Gate) is preserved so no
    page can disappear from the navigation."""
    from .menu_spec import MENU_TOP_GROUPS
    groups = menu_groups()
    groups.pop('Gate', None)
    out, used = {}, set()
    for top, subs in MENU_TOP_GROUPS:
        d = {}
        for s in subs:
            if s in groups and groups[s]:
                d[s] = groups[s]; used.add(s)
        if d:
            out[top] = d
    rest = {k: v for k, v in groups.items() if k not in used and v}
    if rest:
        out.setdefault('Administration, Security, Reports & Governance', {})
        out['Administration, Security, Reports & Governance'].update(rest)
    return out


def seed_roles():
    if db.val('SELECT COUNT(*) FROM roles'):
        return
    sets = {
        'teacher': ('Teacher', 'teach annotate timesheets approvals helpdesk'),
        'finance': ('Finance', 'fees accounts coa journal trialbalance expenses payroll sales store purchasing procurement export_center timesheets approvals'),
        'manager': ('Management', 'kpi reports accounts trialbalance approvals appraisals recruitment leave notices events helpdesk inventory assets procurement store ticket_board export_center fleet accommodation meal_accounts'),
        'hr': ('Human resources', 'faculty recruitment appraisals payroll timesheets approvals'),
        'reception': ('Reception', 'students cards admissions leads appointments notices events helpdesk whatsapp timesheets approvals'),
        'librarian': ('Librarian', 'library ebooks timesheets approvals'),
        'security': ('Gate security', 'gate attendance timesheets approvals'),
    }
    homes = {'teacher': 'teach.php', 'finance': 'accounts.php', 'manager': 'kpi.php', 'hr': 'faculty.php', 'reception': 'appointments.php',
             'librarian': 'library.php', 'security': 'gate.php', 'staff': ''}
    classroom = {'online_exam', 'teach', 'exams', 'assignments', 'annotate', 'lessons', 'quizzes', 'transcripts', 'thesis', 'portal_admin'}
    staff = []
    for items in menu_groups().values():
        for f in items:
            stem = f[:-4]
            if stem not in classroom and stem not in ADMIN_ONLY:
                staff.append(stem)
    sets['staff'] = ('Other staff', ' '.join(staff))
    for slug, (label, pages) in sets.items():
        db.ex('INSERT IGNORE INTO roles(slug,label,home) VALUES(?,?,?)', [slug, label, homes[slug]])
        for p in pages.split():
            db.ex('INSERT IGNORE INTO role_pages(role,page) VALUES(?,?)', [slug, p + '.php'])


def role_list():
    seed_roles()
    return {r['slug']: r['label'] for r in db.q('SELECT slug,label FROM roles ORDER BY label')}


DETAIL_PAGES = {'receipt.php': 'fees.php', 'reportcard.php': 'exams.php', 'student.php': 'students.php', 'doc_get.php': 'documents.php',
               'batches.php': 'courses.php'}


def can_open(page):
    u = user(); role = (u or {}).get('role', '')
    if role == 'admin' or page in ('index.php', 'features.php', 'logout.php'):
        return True
    if page in ADMIN_LOCKED:
        return False
    cache = g.setdefault('_role_pages', {})
    if role not in cache:
        seed_roles()
        cache[role] = db.col('SELECT page FROM role_pages WHERE role=?', [role])
    return DETAIL_PAGES.get(page, page) in cache[role]


def can_edit(page):
    """False when the role may open the page but only to look at it."""
    role = (user() or {}).get('role', '')
    if role == 'admin':
        return True
    return db.val('SELECT can_edit FROM role_pages WHERE role=? AND page=?', [role, DETAIL_PAGES.get(page, page)], 1) != 0


def page_url(key):
    return '/' if key == 'index.php' else '/' + key[:-4]


def require_login(key):
    """Returns a response when the person must be redirected or refused, otherwise None."""
    if not user():
        from urllib.parse import quote
        nxt = request.path + (('?' + request.query_string.decode('latin-1')) if request.query_string else '')
        return redirect('/login?next=' + quote(nxt, safe=''))
    if not can_open(key):
        return Response('Your role does not have access to this page.', 403)
    if request.method == 'POST' and not can_edit(key):
        return Response('Your role can view this page but not change it.', 403)
    if key == 'index.php' and user()['role'] != 'admin':
        home = str(db.val('SELECT home FROM roles WHERE slug=?', [user()['role']], ''))
        if home and home != 'index.php':
            return redirect(page_url(home))
    return None


PAGES = set()   # registry of every page key registered via @page (v23, used by tests and the menu map)


def page(key, rule=None, methods=('GET', 'POST'), login=True, endpoint=None):
    """Register a page. `key` is the old file name (students.php) and is what the Roles screen stores."""
    rule = rule or page_url(key)
    PAGES.add(key)

    def deco(fn):
        @functools.wraps(fn)
        def wrapper(*a, **kw):
            if login:
                r = require_login(key)
                if r is not None:
                    return r
            return fn(*a, **kw)
        app.add_url_rule(rule, endpoint=endpoint or (key[:-4] if rule == page_url(key) else key[:-4] + '_' + fn.__name__), view_func=wrapper, methods=list(methods))
        return wrapper
    return deco


def menu_badges(admin):
    out = {}
    q = {'leave.php': "SELECT COUNT(*) FROM leave_requests WHERE status='pending'"}
    for stem, m in MODULES.items():
        if m.get('badge') and (not m.get('admin') or admin):
            q[stem + '.php'] = m['badge']
    for f, sql in q.items():
        try:
            n = int(db.val(sql) or 0)
            if n > 0: out[f] = n
        except Exception:
            pass
    return out


CSRF_EXEMPT = {'/api/scan', '/face', '/api/v2/scan'}   # /api/v2 uses bearer-token auth instead


@app.before_request
def _before():
    if cfg('force_https') and not is_https() and request.host.split(':')[0] not in ('localhost', '127.0.0.1') and re.fullmatch(r'[A-Za-z0-9.-]+(:\d+)?', request.host or ''):
        return redirect('https://' + request.host + request.full_path.rstrip('?'), 301)
    if request.method == 'POST' and request.path not in CSRF_EXEMPT and not request.path.endswith('.php'):   # .php = old address, only redirects
        if not csrf_ok(request.form.get('csrf', '')):
            return Response('Form expired. Go back, reload the page and try again.', 419)
        if user():
            audit(request.path.strip('/') + '.php ' + (request.form.get('action') or 'submit') + (' #%d' % int(request.form['id']) if request.form.get('id', '').isdigit() else ''))


@app.after_request
def _after(resp):
    if is_https():
        app.config['SESSION_COOKIE_SECURE'] = True
        resp.headers.setdefault('Strict-Transport-Security', 'max-age=31536000; includeSubDomains')
    # modern security headers on every response
    resp.headers.setdefault('X-Content-Type-Options', 'nosniff')
    resp.headers.setdefault('X-Frame-Options', 'DENY')
    resp.headers.setdefault('Referrer-Policy', 'strict-origin-when-cross-origin')
    resp.headers.setdefault('Permissions-Policy', 'camera=(self), microphone=(), geolocation=()')
    resp.headers.setdefault('Content-Security-Policy',
                            "default-src 'self'; style-src 'self' 'unsafe-inline'; script-src 'self' 'unsafe-inline'; "
                            "img-src 'self' data: blob:; connect-src 'self'; frame-ancestors 'none'; base-uri 'self'")
    return resp


# ---------------- structured logging (SG_LOG_JSON=1) ----------------
def _setup_logging():
    if os.environ.get('SG_LOG_JSON') != '1':
        return

    class _Json(logging.Formatter):
        def format(self, rec):
            import json as _j
            base = {'t': self.formatTime(rec), 'level': rec.levelname, 'msg': rec.getMessage()}
            if rec.exc_info:
                import traceback
                base['exc'] = ''.join(traceback.format_exception(*rec.exc_info))[-2000:]
            return _j.dumps(base, ensure_ascii=False)

    h = logging.StreamHandler()
    h.setFormatter(_Json())
    app.logger.handlers = [h]
    app.logger.setLevel(logging.INFO)


import logging
_setup_logging()


_STARTED = time.time()


@app.route('/healthz')
def _healthz():
    """Plain health probe for Docker / systemd / load balancers (no sign-in)."""
    import time as _t
    try:
        db.val('SELECT 1')
        db_ok = True
    except Exception:
        db_ok = False
    body = {'status': 'ok' if db_ok else 'degraded', 'database': 'up' if db_ok else 'down',
            'version': '26.1', 'uptime_s': int(_t.time() - _STARTED)}
    return Response(json.dumps(body), mimetype='application/json; charset=utf-8',
                    status=200 if db_ok else 503)


@app.teardown_request
def _teardown(exc):
    db.close()


@app.errorhandler(db.DBError)
def _dberr(e):
    app.logger.exception('Database error')
    msg = '\n'.join([
        'Cannot connect to the database. Please follow these steps:',
        '1. Open WampServer from the Start menu and wait for the system tray icon to turn green.',
        '2. Refresh this page.',
        '3. If the error continues, ask your administrator to verify.',
    ])
    return Response(msg, 500, mimetype='text/plain; charset=utf-8')
    
    
    
# ---------------- template helpers ----------------
def money(v):
    try:
        v = float(v or 0)
    except (TypeError, ValueError):
        v = 0.0
    return '{:,.2f} {}'.format(v, cfg('currency') or 'ETB')


@app.template_filter('d')
def _d(v, fmt='d M Y'):
    return php_date(fmt, v) if v not in (None, '') else ''


@app.template_filter('money')
def _money(v): return money(v)


@app.template_filter('nl2br')
def _nl2br(s): return Markup('<br>\n'.join(str(escape(s or '')).splitlines()))


@app.template_filter('cut')
def _cut(s, n=100):
    s = str(s or '')
    return s if len(s) <= n else s[:max(0, n - 1)] + '…'


@app.template_filter('initial')
def _initial(s): return (str(s or '?')[:1]).upper()


@app.context_processor
def _ctx():
    u = user()
    def csrf_field(): return Markup('<input type="hidden" name="csrf" value="%s">' % escape(csrf()))
    def can(p): return can_open(p)
    def badges():
        return menu_badges(True)
    ctx = dict(csrf_field=csrf_field, csrf_token=csrf, school=cfg('school_name'), cfg=cfg, user=u, can=can, money=money,
               page_url=page_url, currency=cfg('currency') or 'ETB', today=today(), is_https=is_https)
    return ctx


def render(tpl, title='', active='', **kw):
    """Render a page inside the standard layout (15-group menu, flash, footer)."""
    groups = top_menu_groups()
    jump = {'Dashboard': 'index.php', 'Gate': 'gate.php', 'Features': 'features.php'}
    for menus in groups.values():
        for items in menus.values():
            for f, l in items.items():
                jump[l] = f
    # the menu only lists what the person's role may open (admins see everything)
    visible = {}
    for gl, menus in groups.items():
        vd = {}
        for gname, items in menus.items():
            vitems = {f: l for f, l in items.items() if can_open(f)}
            if vitems:
                vd[gname] = vitems
        if vd:
            visible[gl] = vd
    fl = session.pop('flash', None); fe = session.pop('flash_err', False)
    badges = menu_badges(True) if user() else {}
    from .menu_spec import TOP_SHORT, TOP_ICON
    short = {k: TOP_SHORT.get(k, k) for k in visible}
    icons = {k: TOP_ICON.get(k, '•') for k in visible}
    return render_template(tpl, title=title, active=active, nav=visible, short=short, icons=icons, jump=jump, badges=badges, flash_msg=fl, flash_err=fe,
                           last_group=(list(visible)[-1] if visible else ''), **kw)


def redir(url):
    return redirect(url)


def save_photo(f):
    """Student photo upload. Returns the stored file name, or None when no file was chosen."""
    if f is None or not f.filename:
        return None
    data = f.read()
    if len(data) > 2 * 1024 * 1024:
        raise ValueError('Photo must be a JPG, PNG or WebP under 2 MB.')
    kinds = {b'\xff\xd8\xff': 'jpg', b'\x89PNG\r\n\x1a\n': 'png'}
    ext = next((e for sig, e in kinds.items() if data.startswith(sig)), None)
    if ext is None and data[:4] == b'RIFF' and data[8:12] == b'WEBP':
        ext = 'webp'
    if not ext:
        raise ValueError('Photo must be a JPG, PNG or WebP image.')
    name = secrets.token_hex(12) + '.' + ext
    try:
        with open(os.path.join(C.UPLOADS, name), 'wb') as fh: fh.write(data)
    except OSError:
        raise ValueError('Could not save the photo. Check that uploads/ is writable.')
    return name


def csv_response(filename, head, rows):
    import csv, io
    from .phpcompat import csv_cell
    buf = io.StringIO(); w = csv.writer(buf)
    w.writerow(head)
    for r in rows:
        w.writerow([csv_cell(c) for c in r])
    resp = Response('\ufeff' + buf.getvalue(), mimetype='text/csv; charset=utf-8')
    resp.headers['Content-Disposition'] = 'attachment; filename="%s"' % filename
    return resp


def valid_phone_or_blank(p): return p
