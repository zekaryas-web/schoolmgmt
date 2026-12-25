import io, os, re, sys, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import app as _app
from sg.web import app
from sg import db
c = app.test_client(); fails = []
tok = lambda h: (re.search(r'name="csrf" value="([^"]+)"', h) or re.search(r'const CSRF = "([^"]+)"', h)).group(1)
T = lambda p: tok(c.get(p).get_data(as_text=True))
def check(n, cond): print(('OK   ' if cond else 'FAIL ') + n); cond or fails.append(n)
c.post('/login', data={'username': 'admin', 'password': 'TestPassw0rd!', 'csrf': T('/login')})
sid = db.val("SELECT id FROM students WHERE code='STU-TEST1'")

c.post('/timesheets', data={'csrf': T('/timesheets'), 'action': 'in'}); check('clock in', db.val("SELECT COUNT(*) FROM staff_time WHERE clock_out IS NULL") >= 1)
c.post('/timesheets', data={'csrf': T('/timesheets'), 'action': 'out'}); check('clock out', db.val("SELECT COUNT(*) FROM staff_time WHERE clock_out IS NULL") == 0)
check('timesheet csv', c.get('/timesheets?export=1').status_code == 200)

c.post('/library', data={'csrf': T('/library'), 'action': 'book', 'title': 'Maths 5', 'copies': '1'})
bid = db.val('SELECT MAX(id) FROM books')
c.post('/library', data={'csrf': T('/library'), 'action': 'issue', 'code': 'stu-test1', 'book_id': bid, 'days': '7'}); check('book issued', db.val('SELECT COUNT(*) FROM book_loans WHERE book_id=? AND returned_on IS NULL', [bid]) == 1)
c.post('/library', data={'csrf': T('/library'), 'action': 'issue', 'code': 'STU-TEST1', 'book_id': bid, 'days': '7'}); check('no second copy', db.val('SELECT COUNT(*) FROM book_loans WHERE book_id=?', [bid]) == 1)

aid = db.val('SELECT id FROM applications ORDER BY id DESC LIMIT 1')
if aid:
    c.post('/admissions', data={'csrf': T('/admissions'), 'action': 'enroll', 'id': aid}); check('applicant enrolled as student', db.val('SELECT COUNT(*) FROM students WHERE code LIKE ?', ['ADM-%']) >= 1)

r = c.post('/documents', data={'csrf': T('/documents'), 'title': 'Policy', 'file': (io.BytesIO(b'%PDF-1.4 hello'), 'policy.pdf')}, content_type='multipart/form-data')
did = db.val('SELECT MAX(id) FROM documents'); check('document stored + downloadable', did and c.get('/doc_get?id=%d' % did).data.startswith(b'%PDF'))
bad = c.post('/documents', data={'csrf': T('/documents'), 'file': (io.BytesIO(b'x'), 'evil.php')}, content_type='multipart/form-data'); check('.php upload refused', db.val("SELECT COUNT(*) FROM documents WHERE orig_name='evil.php'") == 0)

c.post('/polls', data={'csrf': T('/polls'), 'action': 'create', 'kind': 'Poll', 'question': 'Lunch?', 'options': 'Rice\nPasta'})
pid = db.val('SELECT MAX(id) FROM polls'); oid = db.val('SELECT MIN(id) FROM poll_options WHERE poll_id=?', [pid])
c.post('/polls', data={'csrf': T('/polls'), 'action': 'vote', 'id': pid, 'option': oid}); c.post('/polls', data={'csrf': T('/polls'), 'action': 'vote', 'id': pid, 'option': oid})
check('one vote per person', db.val('SELECT COUNT(*) FROM poll_votes WHERE poll_id=?', [pid]) == 1)

c.post('/quizzes', data={'csrf': T('/quizzes'), 'action': 'create', 'title': 'Q1', 'pass_pct': '50'}); zid = db.val('SELECT MAX(id) FROM quizzes')
c.post('/quizzes', data={'csrf': T('/quizzes'), 'action': 'question', 'quiz': zid, 'question': '2+2', 'opt_a': '3', 'opt_b': '4', 'correct': 'B'})
c.post('/quizzes', data={'csrf': T('/quizzes'), 'action': 'publish', 'quiz': zid})
qid = db.val('SELECT id FROM quiz_questions WHERE quiz_id=?', [zid])
c.post('/quizzes', data={'csrf': T('/quizzes'), 'action': 'submit', 'quiz': zid, 'code': 'STU-TEST1', 'a[%d]' % qid: 'B'}); check('quiz marked 1/1', db.val('SELECT score FROM quiz_attempts WHERE quiz_id=?', [zid]) == 1)

c.post('/esign', data={'csrf': T('/esign'), 'action': 'create', 'title': 'Consent', 'body': 'I agree.', 'signer_name': 'Parent'})
row = db.q1('SELECT * FROM esign_requests ORDER BY id DESC LIMIT 1'); anon = app.test_client()
pg = anon.get('/sign?t=' + row['token']).get_data(as_text=True); check('public sign page', 'I agree.' in pg)
import base64
png = 'data:image/png;base64,' + base64.b64encode(b'\x89PNG' + os.urandom(600)).decode()
anon.post('/sign?t=' + row['token'], data={'csrf': tok(pg), 'typed_name': 'Parent', 'agree': '1', 'signature': png}); check('signed', db.val('SELECT status FROM esign_requests WHERE id=?', [row['id']]) == 'Signed')

c.post('/forum', data={'csrf': T('/forum'), 'action': 'thread', 'title': 'Hi', 'body': 'First', 'kind': 'Community'}); check('forum thread', db.val('SELECT COUNT(*) FROM forum_posts') >= 1)
check('whatsapp link', 'wa.me/251911223344' in c.get('/whatsapp').get_data(as_text=True))
c.post('/studio', data={'csrf': T('/studio'), 'action': 'create', 'title': 'Visitors', 'fields': 'Name,Reason'}); fid = db.val('SELECT MAX(id) FROM studio_forms')
c.post('/studio?id=%d' % fid, data={'csrf': T('/studio'), 'f[0]': 'Abebe', 'f[1]': 'Meeting'}); check('studio record + csv', 'Abebe' in c.get('/studio?id=%d&csv=1' % fid).get_data(as_text=True))

# --- online exam + student portal
c.post('/users', data={'csrf': T('/users'), 'username': 'teach1', 'password': 'Teacher#123', 'role': 'teacher'})
c.post('/online_exam', data={'csrf': T('/online_exam'), 'action': 'create', 'title': 'Midterm', 'class': 'Grade 5:Math'}); eid = db.val('SELECT MAX(id) FROM quizzes')
c.post('/online_exam?id=%d' % eid, data={'csrf': T('/online_exam'), 'action': 'choice', 'question': '1+1', 'a': '1', 'b': '2', 'correct': 'B'})
c.post('/online_exam?id=%d' % eid, data={'csrf': T('/online_exam'), 'action': 'written', 'question': 'Capital of Ethiopia', 'answer': 'Addis Ababa', 'points': '2'})
c.post('/online_exam?id=%d' % eid, data={'csrf': T('/online_exam'), 'action': 'schedule', 'opens': '2026-01-01T08:00', 'closes': '2030-01-01T08:00', 'minutes': '30'})
check('exam scheduled+published', db.val('SELECT status FROM quizzes WHERE id=?', [eid]) == 'Published')
c.post('/portal_admin', data={'csrf': T('/portal_admin'), 'action': 'pin', 'code': 'STU-TEST1', 'pin': '123456'})
st = app.test_client(); h = st.get('/portal').get_data(as_text=True)
st.post('/portal', data={'csrf': tok(h), 'action': 'login', 'code': 'STU-TEST1', 'pin': '000000'}); check('wrong PIN refused', 'Wrong student ID' in st.get('/portal').get_data(as_text=True))
st.post('/portal', data={'csrf': tok(st.get('/portal').get_data(as_text=True)), 'action': 'login', 'code': 'STU-TEST1', 'pin': '123456'})
home = st.get('/portal').get_data(as_text=True); check('student signed in', 'Sign out' in home and 'Midterm' in home)
ex = st.get('/portal?take=%d' % eid).get_data(as_text=True); check('exam page has no answers leaked', '1+1' in ex and 'correct' not in ex.lower().replace('violations', ''))
q1 = db.val('SELECT id FROM quiz_questions WHERE quiz_id=?', [eid]); w1 = db.val('SELECT id FROM written_questions WHERE quiz_id=?', [eid])
st.post('/portal', data={'csrf': tok(ex), 'action': 'submit', 'quiz': eid, 'a[%d]' % q1: 'B', 'w[%d]' % w1: 'addis ababa'})
check('portal quiz scored 3/3 (auto-marked)', db.q1('SELECT score,total FROM quiz_attempts WHERE quiz_id=? AND taken_by="portal"', [eid]) == {'score': 3, 'total': 3})
st.post('/portal', data={'csrf': tok(home), 'action': 'submit', 'quiz': eid}); check('double submit ignored', db.val('SELECT COUNT(*) FROM quiz_attempts WHERE quiz_id=? AND taken_by="portal"', [eid]) == 1)
st.post('/portal', data={'csrf': tok(st.get('/portal').get_data(as_text=True)), 'action': 'logout'})
tid = db.val("SELECT id FROM users WHERE username='teach1'")
c.post('/users', data={'csrf': T('/users'), 'action': 'classes', 'teacher': 'teach1', 'classes': 'Grade 5:Math, Grade 6:Art'})
check('teacher classes saved', db.val('SELECT COUNT(*) FROM teacher_classes WHERE user_id=?', [tid]) == 2)
tc = app.test_client(); tc.post('/login', data={'username': 'teach1', 'password': 'Teacher#123', 'csrf': tok(tc.get('/login').get_data(as_text=True))})
check('teacher home is /teach', tc.get('/').headers.get('Location', '').endswith('/teach'))
check('teacher sees own exam', 'Midterm' in tc.get('/online_exam').get_data(as_text=True))
check('teacher blocked from fees', tc.get('/fees').status_code == 403)
check('teacher blocked from users', tc.get('/users').status_code == 403)
db.ex("INSERT INTO quizzes(title,subject,grade,created_by,created_at) VALUES('Other','Art','Grade 9','x',NOW())")
check('teacher cannot see other class exam', 'Other' not in tc.get('/online_exam').get_data(as_text=True))
print('failures:', fails); sys.exit(1 if fails else 0)
