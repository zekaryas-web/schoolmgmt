"""REST API v2 — a modern JSON interface for mobile apps, dashboards and integrations.

Authentication: `Authorization: Bearer <token>` (tokens created with
`python manage.py create-token <label> [scopes]`). Tokens are stored hashed (sha256),
can be revoked from any MySQL client, and every call is rate limited.

Endpoints (all under /api/v2, all JSON):
  GET  /api/v2/health               service + database status (no token needed)
  GET  /api/v2/students             paged student list (?q= &page= &per_page=)
  GET  /api/v2/students/<id>        one student with today's attendance
  GET  /api/v2/attendance           attendance for a date (?date=YYYY-MM-DD &status=in|out|absent)
  GET  /api/v2/attendance/summary   per-day counts for the last 14 days
  GET  /api/v2/fees/summary         outstanding balance per grade (?grade=)
  GET  /api/v2/fees/unpaid          students with a balance (?grade=, ?page=, ?per_page=)
  GET  /api/v2/scanlog              recent gate scans (?limit=)
  GET  /api/v2/stats                dashboard numbers (students, today, fees, staff)
  GET  /api/v2/grades               per-grade student counts and today's presence
  GET  /api/v2/staff                staff usernames and roles (public data only)
  GET  /api/v2/timetable            weekly timetable (?grade=)
  POST /api/v2/scan                 token-authenticated gate scan (scope: gate)
"""
import functools, hashlib, time
from flask import Blueprint, request, Response, json, g

from . import db
from .web import app, audit

api = Blueprint('api_v2', __name__)

# ---------------- helpers ----------------
def jresp(data, status=200):
    return Response(json.dumps(data), status=status, mimetype='application/json; charset=utf-8')


def jerr(msg, status, **extra):
    body = {'ok': False, 'error': msg}
    body.update(extra)
    return jresp(body, status)


_rate = {}


def rate_ok(key, limit, window=60):
    """Sliding window rate limit per token/IP (in process; enough for one or a few workers)."""
    now = time.time()
    hits = [t for t in _rate.get(key, []) if t > now - window]
    if len(hits) >= limit:
        _rate[key] = hits
        return False
    hits.append(now)
    _rate[key] = hits
    return True


def token_info(raw):
    """Returns the token row when the bearer token is valid, otherwise None."""
    if not raw:
        return None
    h = hashlib.sha256(raw.encode()).hexdigest()
    r = db.q1('SELECT * FROM api_tokens WHERE token_hash=? AND revoked=0', [h])
    if r:
        try:
            db.ex('UPDATE api_tokens SET last_used=NOW(), last_ip=? WHERE id=?',
                  [(request.remote_addr or '')[:45], r['id']])
        except Exception:
            db.ex('UPDATE api_tokens SET last_used=NOW() WHERE id=?', [r['id']])
    return r


def api_auth(scope='read'):
    """Decorator: bearer-token auth + rate limit + audit. `scope` is 'read' or 'gate'."""
    def deco(fn):
        @functools.wraps(fn)
        def wrapper(*a, **kw):
            raw = request.headers.get('Authorization', '')
            if raw.startswith('Bearer '):
                raw = raw[7:].strip()
            try:
                row = token_info(raw)
            except db.DBError:
                return jerr('Database unavailable.', 503)
            key = 'tk%d' % row['id'] if row else ('ip:%s' % request.remote_addr)
            if not rate_ok(key, 240):
                return jerr('Rate limit exceeded. Try again in a minute.', 429)
            if not row or scope not in set((row.get('scopes') or 'read').split()):
                audit('api.denied %s' % request.path, who=key)
                return jerr('Invalid or missing API token (or wrong scope).', 401)
            g.api_token = row
            return fn(*a, **kw)
        return wrapper
    return deco


def page_params(default=50, maxp=200):
    try:
        page = max(1, int(request.args.get('page', 1)))
        per = min(maxp, max(1, int(request.args.get('per_page', default))))
    except ValueError:
        raise ValueError('page and per_page must be integers')
    return page, per


def int_arg(name, default, lo=1, hi=500):
    try:
        return min(hi, max(lo, int(request.args.get(name, default))))
    except ValueError:
        raise ValueError('%s must be an integer' % name)


# ---------------- endpoints ----------------
@api.get('/health')
def health():
    try:
        db.val('SELECT 1')
        db_ok = True
    except Exception:
        db_ok = False
    return jresp({'ok': True, 'version': '18.0', 'database': 'up' if db_ok else 'down',
                  'time': str(db.val('SELECT NOW()')) if db_ok else None})


@api.get('/students')
@api_auth('read')
def students():
    page, per = page_params()
    q = (request.args.get('q') or '').strip()
    where, params = '', []
    if q:
        where = 'WHERE full_name LIKE ? OR code LIKE ? OR grade LIKE ?'
        params = ['%' + q + '%'] * 3
    total = db.val('SELECT COUNT(*) FROM students ' + where, params) or 0
    rows = db.q('SELECT id, code, full_name, grade, photo, is_inside, active FROM students ' + where +
                ' ORDER BY full_name LIMIT ? OFFSET ?', params + [per, (page - 1) * per])
    return jresp({'ok': True, 'total': total, 'page': page, 'per_page': per, 'data': rows})


@api.get('/students/<int:sid>')
@api_auth('read')
def student_detail(sid):
    s = db.q1('SELECT id, code, full_name, grade, photo, is_inside, active FROM students WHERE id=?', [sid])
    if not s:
        return jerr('Student not found.', 404)
    s['guardians'] = db.q('SELECT name, phone, email, channel FROM guardians WHERE student_id=?', [sid])
    s['today_attendance'] = db.q('SELECT event_type, scanned_at FROM attendance WHERE student_id=? AND DATE(scanned_at)=CURDATE() ORDER BY id', [sid])
    return jresp({'ok': True, 'data': s})


@api.get('/attendance')
@api_auth('read')
def attendance():
    date = request.args.get('date') or str(db.val('SELECT CURDATE()'))
    status = request.args.get('status', '')
    rows = db.q('SELECT s.id, s.code, s.full_name, s.grade, '
                "MIN(CASE WHEN a.event_type='in' THEN a.scanned_at END) first_in, "
                "MAX(CASE WHEN a.event_type='out' THEN a.scanned_at END) last_out "
                'FROM students s LEFT JOIN attendance a ON a.student_id=s.id AND DATE(a.scanned_at)=? '
                'WHERE s.active=1 GROUP BY s.id, s.code, s.full_name, s.grade ORDER BY s.full_name', [date])
    if status == 'absent':
        rows = [r for r in rows if not r.get('first_in')]
    elif status == 'in':
        rows = [r for r in rows if r.get('first_in')]
    elif status == 'out':
        rows = [r for r in rows if r.get('last_out')]
    return jresp({'ok': True, 'date': date, 'count': len(rows), 'data': rows})


@api.get('/attendance/summary')
@api_auth('read')
def attendance_summary():
    rows = db.q("SELECT DATE(scanned_at) d, SUM(event_type='in') ins, SUM(event_type='out') outs "
                'FROM attendance WHERE scanned_at >= CURDATE() - INTERVAL 14 DAY GROUP BY DATE(scanned_at) ORDER BY d')
    return jresp({'ok': True, 'data': rows})


@api.get('/fees/summary')
@api_auth('read')
def fees_summary():
    grade = request.args.get('grade', '')
    where, params = ('AND s.grade=?', [grade]) if grade else ('', [])
    rows = db.q('SELECT st.grade, COUNT(*) students, '
                'COALESCE(SUM(inv.billed),0) billed, COALESCE(SUM(pay.paid),0) collected '
                'FROM students st '
                'LEFT JOIN (SELECT student_id, SUM(amount) billed FROM fee_invoices GROUP BY student_id) inv ON inv.student_id=st.id '
                'LEFT JOIN (SELECT student_id, SUM(amount) paid FROM fee_payments GROUP BY student_id) pay ON pay.student_id=st.id '
                'WHERE st.active=1 ' + where.replace('s.grade', 'st.grade') + ' GROUP BY st.grade ORDER BY st.grade', params)
    for r in rows:
        r['outstanding'] = round(float(r['billed']) - float(r['collected']), 2)
    return jresp({'ok': True, 'data': rows})


@api.get('/fees/unpaid')
@api_auth('read')
def fees_unpaid():
    page, per = page_params()
    grade = request.args.get('grade', '')
    where, params = ('AND s.grade=?', [grade]) if grade else ('', [])
    total = db.val('SELECT COUNT(*) FROM students s WHERE s.active=1 AND '
                   '(SELECT COALESCE(SUM(inv.amount),0) FROM fee_invoices inv WHERE inv.student_id=s.id) > '
                   '(SELECT COALESCE(SUM(fp.amount),0) FROM fee_payments fp WHERE fp.student_id=s.id) ' + where, params) or 0
    rows = db.q('SELECT s.id, s.code, s.full_name, s.grade, '
                '(SELECT COALESCE(SUM(inv.amount),0) FROM fee_invoices inv WHERE inv.student_id=s.id) billed, '
                '(SELECT COALESCE(SUM(fp.amount),0) FROM fee_payments fp WHERE fp.student_id=s.id) paid '
                'FROM students s WHERE s.active=1 AND '
                '(SELECT COALESCE(SUM(inv.amount),0) FROM fee_invoices inv WHERE inv.student_id=s.id) > '
                '(SELECT COALESCE(SUM(fp.amount),0) FROM fee_payments fp WHERE fp.student_id=s.id) ' + where +
                ' ORDER BY s.full_name LIMIT ? OFFSET ?', params + [per, (page - 1) * per])
    for r in rows:
        r['balance'] = round(float(r['billed']) - float(r['paid']), 2)
    return jresp({'ok': True, 'total': total, 'page': page, 'per_page': per, 'data': rows})


@api.get('/scanlog')
@api_auth('read')
def scanlog():
    try:
        limit = int_arg('limit', 50)
    except ValueError as e:
        return jerr(str(e), 400)
    rows = db.q('SELECT a.scanned_at ts, a.event_type, a.device, s.code, s.full_name, s.grade '
                'FROM attendance a JOIN students s ON s.id=a.student_id ORDER BY a.id DESC LIMIT ?', [limit])
    return jresp({'ok': True, 'count': len(rows), 'data': rows})


@api.get('/stats')
@api_auth('read')
def stats():
    """v15: the dashboard numbers in one call — students, present now, fees, messages."""
    ins = db.val("SELECT COUNT(DISTINCT student_id) FROM attendance WHERE event_type='in' "
                 'AND DATE(scanned_at)=CURDATE()') or 0
    outs = db.val("SELECT COUNT(DISTINCT student_id) FROM attendance WHERE event_type='out' "
                  'AND DATE(scanned_at)=CURDATE()') or 0
    billed = float(db.val('SELECT COALESCE(SUM(amount),0) FROM fee_invoices') or 0)
    paid = float(db.val('SELECT COALESCE(SUM(amount),0) FROM fee_payments') or 0)
    return jresp({'ok': True, 'data': {
        'students_total': int(db.val('SELECT COUNT(*) FROM students WHERE active=1') or 0),
        'students_inside': int(db.val('SELECT COUNT(*) FROM students WHERE is_inside=1 AND active=1') or 0),
        'scans_in_today': int(ins), 'scans_out_today': int(outs),
        'students_absent_today': max(0, int(db.val('SELECT COUNT(*) FROM students WHERE active=1') or 0) - int(ins)),
        'fees_billed': round(billed, 2), 'fees_paid': round(paid, 2),
        'fees_outstanding': round(billed - paid, 2),
        'staff_total': int(db.val('SELECT COUNT(*) FROM users') or 0),
    }})


@api.get('/grades')
@api_auth('read')
def grades():
    """v15: every grade/class with its student count and today's attendance."""
    rows = db.q('SELECT s.grade, COUNT(*) students, '
                "SUM(EXISTS(SELECT 1 FROM attendance a WHERE a.student_id=s.id AND a.event_type='in' "
                'AND DATE(a.scanned_at)=CURDATE())) present_today '
                'FROM students s WHERE s.active=1 AND s.grade<>\'\' GROUP BY s.grade ORDER BY s.grade')
    return jresp({'ok': True, 'count': len(rows), 'data': rows})


@api.get('/staff')
@api_auth('read')
def staff():
    """v15: staff user list (usernames and roles only — no hashes, no emails)."""
    rows = db.q('SELECT username, role FROM users ORDER BY role, username')
    return jresp({'ok': True, 'count': len(rows), 'data': rows})


@api.get('/timetable')
@api_auth('read')
def timetable():
    """v15: the weekly timetable, optionally filtered by grade (?grade=)."""
    grade = (request.args.get('grade') or '').strip()
    rows = db.q("SELECT grade, day_no, start_time, end_time, subject, teacher, room "
                'FROM timetable WHERE (?=\'\' OR grade=?) ORDER BY grade, day_no, start_time', [grade, grade])
    return jresp({'ok': True, 'count': len(rows), 'data': rows})


@api.post('/scan')
@api_auth('gate')
def scan():
    """Token-authenticated gate scan: same core as the reader endpoint /api/scan."""
    from .scan import process_scan
    body = request.get_json(silent=True) or {}
    code = (request.form.get('code') or body.get('code') or '').strip()
    if not code:
        return jerr('Missing "code" (the student card / fingerprint id).', 400)
    res = process_scan(code, device='api')
    return jresp(res, 200 if res.get('ok') else 422)


# ---------------- error handling ----------------
@api.errorhandler(ValueError)
def _badreq(e):
    return jerr(str(e), 400)


app.register_blueprint(api, url_prefix='/api/v2')
