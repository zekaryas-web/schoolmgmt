"""Opens every generic module page, saves one row through the form, and exports CSV."""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import app as _app
from sg.web import app, MODULES
from sg.views.modkit import module
from sg import db

c = app.test_client()
def token(h): return (re.search(r'name="csrf" value="([^"]+)"', h) or re.search(r'const CSRF = "([^"]+)"', h)).group(1)
c.post('/login', data={'username': os.environ.get('SG_TEST_ADMIN', 'admin'), 'password': os.environ.get('SG_TEST_PW', 'TestPassw0rd!'), 'csrf': token(c.get('/login').get_data(as_text=True))})
bad = 0
for stem, m0 in MODULES.items():
    if m0.get('bespoke'): continue
    m = module(stem); url = '/' + stem
    r = c.get(url); ok = r.status_code == 200
    t = token(r.get_data(as_text=True)) if ok else ''
    data = {'csrf': t}
    for k, d in m['fields'].items():
        if k == 'student_id': data[k] = str(db.val('SELECT MIN(id) FROM students') or '')
        elif d['type'] == 'select':
            o = d['opts'] if isinstance(d['opts'], list) else ['']
            data[k] = o[0] if o else ''
        elif d['type'] == 'date': data[k] = '2026-12-18'
        elif d['type'] == 'number': data[k] = '5'
        elif d['type'] == 'time': data[k] = '09:30'
        else: data[k] = 'Test ' + k
    before = db.val('SELECT COUNT(*) FROM `%s`' % m['table'])
    rp = c.post(url, data=data); after = db.val('SELECT COUNT(*) FROM `%s`' % m['table'])
    r2 = c.get(url); rx = c.get(url + '?export=1')
    good = ok and rp.status_code == 302 and after == before + 1 and r2.status_code == 200 and rx.status_code == 200
    # status / adjust / delete on that row
    if good and m.get('status'):
        rid = db.val('SELECT MAX(id) FROM `%s`' % m['table'])
        rs = c.post(url, data={'csrf': token(r2.get_data(as_text=True)), 'action': 'status', 'id': rid, 'status': m['status'][-1], 'note': 'n'})
        good = good and db.val('SELECT `%s` FROM `%s` WHERE id=?' % (m['status_col'], m['table']), [rid]) == m['status'][-1]
    if good:
        rid = db.val('SELECT MAX(id) FROM `%s`' % m['table'])
        c.post(url, data={'csrf': token(r2.get_data(as_text=True)), 'action': 'delete', 'id': rid})
        good = db.val('SELECT COUNT(*) FROM `%s`' % m['table']) == before
    bad += not good
    print('OK  ' if good else 'FAIL', stem, r.status_code, rp.status_code, before, after)
    if not good: print('   ', (rp.get_data(as_text=True) or '')[:300])
print('failures:', bad); sys.exit(1 if bad else 0)
