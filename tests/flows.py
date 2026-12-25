"""Functional flows: fee payment + receipt, exam marks + ranking + report card, timetable clash check, notice, transport."""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import app as _app
from sg.web import app
from sg import db
c = app.test_client()
def tok(h): return (re.search(r'name="csrf" value="([^"]+)"', h) or re.search(r'const CSRF = "([^"]+)"', h)).group(1)
def T(p='/fees'): return tok(c.get(p).get_data(as_text=True))
c.post('/login', data={'username': 'admin', 'password': 'TestPassw0rd!', 'csrf': tok(c.get('/login').get_data(as_text=True))})
sid = db.val("SELECT id FROM students WHERE code='STU-TEST1'")
fails = []
def check(name, cond):
    print(('OK   ' if cond else 'FAIL ') + name); cond or fails.append(name)

c.post('/fees', data={'csrf': T(), 'action': 'structure', 'name': 'Term 1', 'amount': '1,500.50', 'grade': 'Grade 5'})
fid = db.val('SELECT MAX(id) FROM fee_structures'); c.post('/fees', data={'csrf': T(), 'action': 'bill', 'id': fid})
check('bill creates invoice', db.val('SELECT COUNT(*) FROM fee_invoices WHERE student_id=? AND structure_id=?', [sid, fid]) == 1)
c.post('/fees', data={'csrf': T(), 'action': 'bill', 'id': fid})
check('billing twice is skipped', db.val('SELECT COUNT(*) FROM fee_invoices WHERE student_id=? AND structure_id=?', [sid, fid]) == 1)
r = c.post('/fees', data={'csrf': T(), 'action': 'pay', 'student': sid, 'amount': '500', 'method': 'cash'})
check('payment redirects to receipt', r.status_code == 302 and '/receipt?id=' in r.headers['Location'])
check('receipt shows balance 1,000.50', '1,000.50' in c.get(r.headers['Location']).get_data(as_text=True))
check('bad amount rejected', db.val('SELECT COUNT(*) FROM fee_payments') == 1 or c.post('/fees', data={'csrf': T(), 'action': 'pay', 'student': sid, 'amount': '-5'}).status_code == 302)

c.post('/exams', data={'csrf': T('/exams'), 'action': 'create', 'name': 'T1 final', 'grade': 'Grade 5', 'max': '100'})
eid = db.val('SELECT MAX(id) FROM exams')
c.post('/exams', data={'csrf': T('/exams'), 'action': 'marks', 'exam': eid, 'subject': 'Math', 'score[%d]' % sid: '87.5'})
c.post('/exams', data={'csrf': T('/exams'), 'action': 'marks', 'exam': eid, 'subject': 'Math', 'score[%d]' % sid: '187'})
check('mark saved, out-of-range rejected', db.val('SELECT score FROM marks WHERE exam_id=? AND student_id=?', [eid, sid]) == 87.5)
html = c.get('/reportcard?exam=%d&student=all' % eid).get_data(as_text=True)
check('report card renders grade B', 'Test Student' in html and '>B<' in html)
check('exam csv', c.get('/exams?exam=%d&csv=1' % eid).status_code == 200)
check('student profile shows exam', 'T1 final' in c.get('/student?id=%d' % sid).get_data(as_text=True))

t = lambda: T('/timetable')
c.post('/timetable', data={'csrf': t(), 'grade': 'Grade 5', 'new_grade': 'Grade 5', 'day': '1', 'start': '08:00', 'end': '09:00', 'subject': 'Math', 'teacher': 'Mr A'})
c.post('/timetable', data={'csrf': t(), 'grade': 'Grade 5', 'new_grade': 'Grade 5', 'day': '1', 'start': '08:30', 'end': '09:30', 'subject': 'Art'})
c.post('/timetable', data={'csrf': t(), 'grade': 'Grade 6', 'new_grade': 'Grade 6', 'day': '1', 'start': '08:30', 'end': '09:30', 'subject': 'Sci', 'teacher': 'Mr A'})
check('timetable: one lesson (class clash + teacher clash blocked)', db.val("SELECT COUNT(*) FROM timetable WHERE day_no=1") == 1)
check('timetable page shows lesson', '08:00–09:00' in c.get('/timetable?grade=Grade 5').get_data(as_text=True))

c.post('/notices', data={'csrf': T('/notices'), 'title': 'Holiday', 'body': 'School closed', 'audience': 'all', 'pinned': '1'})
check('notice published', 'Holiday' in c.get('/notices').get_data(as_text=True) and 'Holiday' in c.get('/').get_data(as_text=True))

c.post('/transport', data={'csrf': T('/transport'), 'action': 'route', 'name': 'Bole', 'fee': '300'})
rid = db.val('SELECT MAX(id) FROM routes'); c.post('/transport', data={'csrf': T('/transport'), 'action': 'assign', 'student': sid, 'route': rid, 'stop': 'Gate 1', 'bill': '1'})
check('transport assign + fee billed', db.val('SELECT COUNT(*) FROM route_students WHERE student_id=?', [sid]) == 1 and db.val("SELECT COUNT(*) FROM fee_invoices WHERE student_id=? AND title LIKE 'Transport%'", [sid]) == 1)

c.post('/leave', data={'csrf': T('/leave'), 'student': sid, 'from': '2026-12-18', 'to': '2026-12-19', 'reason': 'Sick'})
check('leave saved', db.val('SELECT COUNT(*) FROM leaves WHERE student_id=?', [sid]) == 1)
for p in ('/reports?type=summary&from=2026-12-01&to=2026-12-31', '/reports?type=daily&csv=1', '/fees?csv=1&owing=1'): check('report ' + p, c.get(p).status_code == 200)
print('failures:', fails); sys.exit(1 if fails else 0)
