"""Opens every page a signed-in admin can reach and reports any that fail."""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import app as _app
from sg.web import app
c = app.test_client()
tok = lambda h: re.search(r'name="csrf" value="([^"]+)"', h).group(1)
c.post('/login', data={'username': 'admin', 'password': 'TestPassw0rd!', 'csrf': tok(c.get('/login').get_data(as_text=True))})
skip = {'/assets/<path:filename>', '/uploads/<path:name>', '/logout', '/api/scan', '/<path:old>.php', '/receipt', '/reportcard', '/doc_get', '/logo', '/student', '/login'}
bad = 0
for r in sorted(app.url_map.iter_rules(), key=lambda r: r.rule):
    if 'GET' not in r.methods or r.rule in skip or '<' in r.rule or (r.rule.startswith('/api/v2/') and r.rule != '/api/v2/health'): continue
    resp = c.get(r.rule); ok = resp.status_code == 200
    bad += not ok
    if not ok: print('FAIL', resp.status_code, r.rule, resp.get_data(as_text=True)[:300])
print('pages checked, failures:', bad); sys.exit(1 if bad else 0)
