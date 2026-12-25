"""Gate scan logic: resolve a card/fingerprint number, record entry or exit, queue the family alerts."""
import json, os, time
from filelock import FileLock
from datetime import datetime
from . import cfg as C, db
from .cfg import cfg
from .phpcompat import ts as to_ts, php_date

FACE_FILE = os.path.join(C.STORAGE, 'faces.json')


def faces():
    try:
        with open(FACE_FILE, encoding='utf-8') as f:
            return json.load(f) or {}
    except (OSError, ValueError):
        return {}


def face_store(code, samples):
    with FileLock(FACE_FILE + '.lock'):
        allf = faces()
        if samples: allf[code] = samples
        else: allf.pop(code, None)
        try:
            with open(FACE_FILE, 'w', encoding='utf-8') as f: json.dump(allf, f)
            return True
        except OSError:
            return False


def render_msg(event, s, ts=None):
    ts = ts or int(time.time())
    out = cfg('templates')[event]
    for k, v in (('{name}', s['full_name']), ('{school}', cfg('school_name')), ('{time}', php_date('h:i A', ts)), ('{date}', php_date('d M Y', ts))):
        out = out.replace(k, v)
    return out


def resolve_code(code):
    """A fingerprint, RFID or NFC id registered on a student's profile points to that student's code."""
    c = (code or '').strip().upper()
    try:
        r = db.val('SELECT s.code FROM credentials c JOIN students s ON s.id=c.student_id WHERE c.value=?', [c])
    except db.DBError:
        r = None
    return str(r) if r else c


def process_scan(code, device='gate', user_id=None, send_now=True, at=None):
    """`at` is the real scan time (unix seconds) for scans that were saved offline on a phone and uploaded later."""
    code = resolve_code(code); ts = at or int(time.time())
    n = 0
    with db.tx():
        s = db.q1('SELECT * FROM students WHERE code=? AND active=1 FOR UPDATE', [code])
        if not s:
            return {'ok': False, 'error': 'Unknown or inactive student ID.'}
        last = db.val('SELECT scanned_at FROM attendance WHERE student_id=? ORDER BY id DESC LIMIT 1', [s['id']])
        if last and abs(ts - to_ts(last)) < int(cfg('debounce_seconds') or 10):
            return {'ok': False, 'duplicate': True, 'error': 'Already scanned a moment ago.', 'name': s['full_name']}
        event = 'out' if s['is_inside'] else 'in'
        now = datetime.fromtimestamp(ts).strftime('%Y-%m-%d %H:%M:%S')
        aid = db.ex('INSERT INTO attendance(student_id,event_type,scanned_at,device,verified_by) VALUES(?,?,?,?,?)', [s['id'], event, now, device[:40], user_id])
        db.ex('UPDATE students SET is_inside=? WHERE id=?', [1 if event == 'in' else 0, s['id']])
        msg = render_msg(event, s, ts)
        ins = 'INSERT INTO notifications(attendance_id,guardian_id,channel,destination,message,created_at) VALUES(?,?,?,?,?,?)'
        for gd in db.q('SELECT * FROM guardians WHERE student_id=?', [s['id']]):
            if gd['channel'] in ('sms', 'both') and gd['phone'] != '':
                db.ex(ins, [aid, gd['id'], 'sms', gd['phone'], msg, now]); n += 1
            if gd['channel'] in ('email', 'both') and gd['email'] != '':
                db.ex(ins, [aid, gd['id'], 'email', gd['email'], msg, now]); n += 1
    if send_now:
        from .messaging import send_pending
        send_pending(aid)
    # v18: push the scan to configured webhooks (billing, BI, Slack, …) in the background
    try:
        from .webhooks import fire
        fire('scan', {'attendance_id': aid, 'student_id': s['id'], 'code': s['code'], 'name': s['full_name'],
                      'grade': s['grade'], 'event': event, 'device': device, 'time': now})
    except Exception:
        pass                       # a broken webhook must never break the gate
    return {'ok': True, 'event': event, 'name': s['full_name'], 'time': php_date('h:i A', now), 'notifications': n, 'attendance_id': aid}
