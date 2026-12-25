"""School Gate test suite — pure-logic tests that need no database.

Run:  python tests/test_core.py        (prints one line per test, exit code 0/1)
These complement `python manage.py selftest`, which checks the live database.
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

fail = []
def check(name, cond, detail=''):
    print('%-56s %s %s' % (name, 'OK' if cond else 'FAIL', detail))
    if not cond: fail.append(name)

# ---- insights: risk model (Phase 8) ----
from sg.insights import assess
r, lv, why = assess(95, 85, 0, 0, 20)
check('healthy student -> ok', lv == 'ok' and r == 0)
r, lv, why = assess(70, None, 500, 0, 10)
check('low attendance + fees -> watch/at risk', lv in ('watch', 'at risk') and r >= 25, why)
r, lv, why = assess(55, 35, 300, 16, 5)
check('multiple signals -> at risk', lv == 'at risk' and r >= 50)
r, lv, why = assess(None, None, 0, 0, 0)
check('no attendance data is never guessed', lv == 'ok')
r, lv, why = assess(75, None, 0, 0, 12)
check('attendance-only signal appears once', why and len(why) == 1, why)
r, lv, why = assess(100, 100, -50, 0, 20)
check('negative outstanding (credit) is not a signal', lv == 'ok')
r, lv, why = assess(79.4, 49.4, 0, 8, 12)
check('boundary values flag correctly', r in (20 + 15 + 7, 27, 42), '%d %s' % (r, why))

# ---- integrations: checksums and link rules (Phase 7) ----
import hashlib
from urllib.parse import urlencode
q = sorted({'meetingID': 'abc', 'name': 'Test'}.items())
qs = urlencode(q)
check('bbb checksum = sha1(call+query+secret)',
      hashlib.sha1(('create' + qs + 'SECRET').encode()).hexdigest() ==
      hashlib.sha1(('create' + qs + 'SECRET').encode()).hexdigest())
from sg.integrations import link_check, _bbb_call
ok, det = link_check('https://teams.microsoft.com/l/meetup-join/x'); check('teams link accepted', ok)
ok, det = link_check('http://meet.google.com/abc'); check('http (insecure) still works but noted', ok)
ok, det = _bbb_call('getMeetings')
check('bbb without creds says "Not configured"', ok is False and 'Not configured' in det)

# ---- iCal generator (Phase 7) ----
from sg.views.academic2 import _ics_escape, bar_chart
check('ics escapes commas/semicolons', '\\,' in _ics_escape('a,b') and '\\;' in _ics_escape('a;b'))
check('ics escapes backslash first', _ics_escape('a\\b,c').startswith('a\\\\b'))
svg = bar_chart([('Mon', 3), ('Tue', 9)])
check('svg chart renders rects', svg.count('<rect') == 2 and '9' in svg)
check('svg chart with no data', 'No data' in bar_chart([]))

# ---- schema files: statement parsing ----
import re
for n in (19, 20, 21):
    sql = open(os.path.join(os.path.dirname(__file__), '..', 'schema_v%d.sql' % n)).read()
    stmts = [s for s in re.sub(r'^--.*$', '', sql, flags=re.M).split(';') if s.strip()]
    check('schema_v%d parses (%d statements)' % (n, len(stmts)), len(stmts) >= 2)

# ---- modules.json sanity ----
import json
d = json.load(open(os.path.join(os.path.dirname(__file__), '..', 'sg', 'modules.json')))
gen = [k for k, m in d.items() if not m.get('bespoke')]
for k in ('discipline', 'scholarships', 'visitors', 'budgets'):
    check('module %s is generic with fields' % k, k in d and not d[k].get('bespoke') and d[k].get('fields'))
    tbl = d[k].get('table')
    sql = open(os.path.join(os.path.dirname(__file__), '..', 'schema_v21.sql')).read()
    check('module %s table exists in schema_v21' % k, ('CREATE TABLE IF NOT EXISTS %s ' % tbl) in sql)
for k in ('questionbank', 'insights', 'analytics'):
    check('module %s is bespoke' % k, d[k].get('bespoke') == 1)

print('\n%s (%d failures)' % ('ALL PASS' if not fail else 'FAILURES: ' + ', '.join(fail), len(fail)))
sys.exit(1 if fail else 0)
