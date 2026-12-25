"""Smoke test: signs in, adds a student, scans in and out, and opens every page. Needs a working database."""
import os, re, sys, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import app as _app
from sg.web import app
from sg import db

c = app.test_client()
def token(html):
    m = re.search(r'name="csrf" value="([^"]+)"', html) or re.search(r'const CSRF = "([^"]+)"', html)
    return m.group(1)
def get_token(path='/login'): return token(c.get(path).get_data(as_text=True))

ADMIN = os.environ.get('SG_TEST_ADMIN', 'admin'); PW = os.environ.get('SG_TEST_PW', 'TestPassw0rd!')
r = c.post('/login', data={'username': ADMIN, 'password': PW, 'csrf': get_token()}, follow_redirects=False)
assert r.status_code == 302, 'login failed %s' % r.status_code
print('login ok')

db.ex("DELETE FROM students WHERE code='STU-TEST1'")   # start clean
t = get_token('/students')
r = c.post('/students', data={'csrf': t, 'action': 'save', 'id': '0', 'full_name': 'Test Student', 'grade': 'Grade 5', 'code': 'STU-TEST1',
                              'g1_name': 'Parent', 'g1_phone': '0911223344', 'g1_email': 'p@example.com', 'g1_channel': 'both'})
assert r.status_code == 302
sid = db.val("SELECT id FROM students WHERE code='STU-TEST1'"); assert sid, 'student not saved'
print('student saved', sid, '| guardians:', db.val('SELECT COUNT(*) FROM guardians WHERE student_id=?', [sid]))

hdr = {'X-CSRF-Token': get_token('/gate'), 'Content-Type': 'application/json'}
r = c.post('/api/scan', json={'code': 'stu-test1'}, headers={'X-CSRF-Token': hdr['X-CSRF-Token']}); print('scan 1:', r.get_json())
assert r.get_json()['event'] == 'in'
r = c.post('/api/scan', json={'code': 'STU-TEST1'}, headers={'X-CSRF-Token': hdr['X-CSRF-Token']}); print('scan 2 (debounce):', r.get_json())
db.ex("UPDATE attendance SET scanned_at=DATE_SUB(scanned_at, INTERVAL 1 HOUR) WHERE student_id=?", [sid])
r = c.post('/api/scan', json={'code': 'STU-TEST1'}, headers={'X-CSRF-Token': hdr['X-CSRF-Token']}); print('scan 3:', r.get_json())
assert r.get_json()['event'] == 'out'
time.sleep(1)
print('notifications:', db.q('SELECT channel,status,destination FROM notifications ORDER BY id'))

bad = 0
for path in sys.argv[1:] or ['/', '/gate', '/students', '/students?id=%d' % sid, '/student?id=%d' % sid, '/attendance', '/attendance?csv=1', '/notifications', '/features', '/leave',
                              '/cards', '/face', '/face?list=1', '/import', '/users', '/roles', '/devices', '/security', '/settings']:
    r = c.get(path)
    ok = r.status_code == 200
    bad += not ok
    print(('OK  ' if ok else 'FAIL'), r.status_code, path)
    if not ok: print(r.get_data(as_text=True)[:400])
print('failures:', bad)
sys.exit(1 if bad else 0)
