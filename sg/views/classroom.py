"""Online exams, teacher view, student portal and shop, no-code studio, marking on work, accounts, hostel rooms."""
import hashlib, hmac, json, os, re, secrets, time
from datetime import datetime
from flask import request, redirect, session, Response, make_response, render_template

from ..web import app, page, render, user, flash, csrf, csrf_ok, login_attempts, verify_password, hash_password, csv_response, money
from .. import cfg as C, db
from ..cfg import cfg
from ..phpcompat import valid_date, today, now_s, ts, php_date, csv_cell
from markupsafe import Markup


def live_room(class_id):
    """Private video room address for an online class (Jitsi Meet). Not guessable without the secret."""
    f = os.path.join(C.STORAGE, 'portal.key')
    if not os.path.isfile(f):
        with open(f, 'w') as fh: fh.write(secrets.token_hex(32))
        os.chmod(f, 0o600)
    key = open(f).read().strip()
    return 'https://meet.jit.si/sg-' + hmac.new(key.encode(), str(class_id).encode(), hashlib.sha256).hexdigest()[:24]


def _dt_local(v):
    for f in ('%Y-%m-%dT%H:%M', '%Y-%m-%d %H:%M', '%Y-%m-%dT%H:%M:%S'):
        try: return datetime.strptime((v or '').strip(), f)
        except ValueError: pass
    return None


# ---------------- online exams (staff side) ----------------
@page('online_exam.php')
def online_exam():
    u = user(); is_t = u['role'] == 'teacher'
    mine = 'EXISTS(SELECT 1 FROM teacher_classes t WHERE t.user_id=%d AND t.grade=q.grade AND t.subject=q.subject)' % int(u['id']) if is_t else '1=1'
    try: eid = int(request.values.get('id') or 0)
    except ValueError: eid = 0
    exam = db.q1('SELECT q.* FROM quizzes q WHERE q.id=? AND ' + mine, [eid]) if eid else None
    if request.method == 'POST':
        f = request.form; act = f.get('action', ''); v = lambda k: (f.get(k) or '').strip()
        if act == 'create':
            g, sub = [x.strip() for x in (v('class') + ':').split(':')][:2]
            ok = v('title') and g and sub and (not is_t or db.val('SELECT COUNT(*) FROM teacher_classes WHERE user_id=? AND grade=? AND subject=?', [u['id'], g, sub]))
            if not ok:
                flash('Enter a title and a class:subject that you teach.', True); return redirect('/online_exam')
            nid = db.ex('INSERT INTO quizzes(title,subject,grade,pass_pct,created_by,created_at) VALUES(?,?,?,50,?,NOW())', [v('title')[:150], sub, g, u['username']])
            return redirect('/online_exam?id=%d' % nid)
        if not exam: return redirect('/online_exam')
        started = db.val('SELECT COUNT(*) FROM quiz_sessions WHERE quiz_id=?', [eid])
        try:
            if act == 'schedule':
                o = _dt_local(v('opens')); c = _dt_local(v('closes'))
                n = db.val('SELECT (SELECT COUNT(*) FROM quiz_questions WHERE quiz_id=?) + (SELECT COUNT(*) FROM written_questions WHERE quiz_id=?)', [eid, eid])
                if not o or not c or c <= o or not n: flash('Add a question, and set a closing time after the opening time.', True)
                else:
                    try: mins = max(1, min(180, int(v('minutes'))))
                    except ValueError: mins = 30
                    db.ex('REPLACE INTO exam_windows VALUES(?,?,?)', [eid, o.strftime('%Y-%m-%d %H:%M:%S'), c.strftime('%Y-%m-%d %H:%M:%S')])
                    db.ex('REPLACE INTO quiz_rules(quiz_id,minutes) VALUES(?,?)', [eid, mins])
                    db.ex("UPDATE quizzes SET status='Published' WHERE id=?", [eid]); flash('Scheduled. It opens and closes by itself.')
            elif act == 'mark':
                row = db.q1('SELECT a.score old, w.points FROM written_answers a JOIN written_questions w ON w.id=a.question_id WHERE w.quiz_id=? AND w.id=? AND a.student_id=?', [eid, int(v('q') or 0), int(v('s') or 0)])
                try: sc = float(v('score'))
                except ValueError: sc = -1
                if row and 0 <= sc <= row['points']:
                    db.ex('UPDATE written_answers SET score=? WHERE question_id=? AND student_id=?', [sc, int(v('q')), int(v('s'))])
                    db.ex("UPDATE quiz_attempts SET score=score+? WHERE quiz_id=? AND student_id=? AND taken_by='portal'", [sc - float(row['old'] or 0), eid, int(v('s'))]); flash('Marked.')
                else: flash('Enter a mark within the points.', True)
            elif started: flash('Students have started, so questions can no longer change.', True)
            elif v('question') == '': flash('Enter the question.', True)
            elif act in ('choice', 'truefalse'):
                o = ['True', 'False', '', ''] if act == 'truefalse' else [v('a'), v('b'), v('c'), v('d')]; k = v('correct')
                i = 'ABCD'.find(k) if len(k) == 1 else -1
                if i < 0 or not o[0] or not o[1] or not o[i]: flash('Fill options A and B and pick a filled correct answer.', True)
                else: db.ex('INSERT INTO quiz_questions(quiz_id,question,opt_a,opt_b,opt_c,opt_d,correct) VALUES(?,?,?,?,?,?,?)', [eid, v('question')[:500]] + o + [k])
            elif act == 'written':
                try: pts = max(1, min(100, int(v('points'))))
                except ValueError: pts = 1
                db.ex('INSERT INTO written_questions(quiz_id,question,answer,points) VALUES(?,?,?,?)', [eid, v('question')[:500], v('answer')[:200], pts])
        except db.DBError: flash('Database error. Nothing was saved.', True)
        return redirect('/online_exam?id=%d' % eid)
    now = now_s(); lst = db.q('SELECT q.id,q.title,q.grade,q.subject,w.opens_at,w.closes_at FROM quizzes q LEFT JOIN exam_windows w ON w.quiz_id=q.id WHERE ' + mine + ' ORDER BY q.id DESC LIMIT 50')
    for q in lst: q['state'] = 'No schedule' if not q['opens_at'] else ('Upcoming' if now < q['opens_at'] else ('Open' if now < q['closes_at'] else 'Closed'))
    ctx = {}
    if exam:
        ctx['questions'] = db.col('SELECT question FROM quiz_questions WHERE quiz_id=? UNION ALL SELECT question FROM written_questions WHERE quiz_id=?', [eid, eid])
        ctx['written'] = db.q('SELECT a.*,w.question,w.points,s.full_name FROM written_answers a JOIN written_questions w ON w.id=a.question_id JOIN students s ON s.id=a.student_id WHERE w.quiz_id=? ORDER BY a.score IS NOT NULL, s.full_name', [eid])
    return render('online_exam.html', 'Online exams', 'online_exam.php', lst=lst, exam=exam, eid=eid, **ctx)


@page('teach.php', methods=('GET', 'POST'))
def teach():
    u = user()
    mine = db.q('SELECT grade, subject FROM teacher_classes WHERE user_id=? ORDER BY grade, subject', [u['id']])
    try: i = int(request.values.get('c') or 0)
    except ValueError: i = 0
    c = mine[i] if 0 <= i < len(mine) else (mine[0] if mine else None)
    if c is None: return render('teach.html', 'My classes', 'teach.php', c=None)
    if not (0 <= i < len(mine)): i = 0
    try: xid = int(request.values.get('exam') or 0)
    except ValueError: xid = 0
    exam = db.q1('SELECT * FROM exams WHERE id=? AND grade=?', [xid, c['grade']])
    if request.method == 'POST':
        f = request.form; act = f.get('action', '')
        if act == 'assign' and (f.get('title') or '').strip():
            db.ex('INSERT INTO assignments(title,subject,grade,due_date,details,created_by,created_at) VALUES(?,?,?,?,?,?,NOW())', [f['title'].strip()[:150], c['subject'], c['grade'], f.get('due') if valid_date(f.get('due')) else None, (f.get('details') or '').strip(), u['username']]); flash('Assignment posted.')
        elif act == 'marks' and exam:
            for sid in db.col('SELECT id FROM students WHERE grade=? AND active=1', [c['grade']]):
                try: v = float(f.get('m[%d]' % sid, ''))
                except ValueError: continue
                if v < 0 or v > float(exam['max_score']): continue
                db.ex('INSERT INTO marks(exam_id,student_id,subject,score) VALUES(?,?,?,?) ON DUPLICATE KEY UPDATE score=VALUES(score)', [exam['id'], sid, c['subject'], v])
            flash('Marks saved.')
        return redirect('/teach?c=%d' % i + ('&exam=%d' % exam['id'] if exam else ''))
    studs = db.q('SELECT s.id,s.code,s.full_name, EXISTS(SELECT 1 FROM attendance a WHERE a.student_id=s.id AND DATE(a.scanned_at)=CURDATE()) here, (SELECT score FROM marks WHERE exam_id=? AND student_id=s.id AND subject=?) score FROM students s WHERE s.grade=? AND s.active=1 ORDER BY s.full_name', [exam['id'] if exam else 0, c['subject'], c['grade']])
    tts = db.q("SELECT ELT(day_no,'Mon','Tue','Wed','Thu','Fri','Sat','Sun') d, start_time, room FROM timetable WHERE grade=? AND subject=? ORDER BY day_no,start_time", [c['grade'], c['subject']])
    live = [{'title': o['title'], 'url': live_room(int(o['id']))} for o in db.q('SELECT id,title FROM online_classes WHERE grade=? ORDER BY id DESC LIMIT 5', [c['grade']])]
    return render('teach.html', 'My classes', 'teach.php', c=c, i=i, mine=mine, exam=exam, exams=db.q('SELECT id,name FROM exams WHERE grade=? ORDER BY id DESC', [c['grade']]), studs=studs, tts=tts, live=live)


# ---------------- portal administration ----------------
@page('portal_admin.php')
def portal_admin():
    admin = user()['role'] == 'admin'
    if request.method == 'POST':
        f = request.form; act = f.get('action', '')
        try:
            if act == 'time':
                db.ex('REPLACE INTO quiz_rules(quiz_id,minutes) VALUES(?,?)', [int(f.get('quiz') or 0), max(1, min(180, int(f.get('minutes') or 20)))]); flash('Time limit saved.')
            elif not admin: flash('Admins only.', True)
            elif act == 'pin':
                sid = db.val('SELECT id FROM students WHERE code=? AND active=1', [(f.get('code') or '').strip().upper()]); pin = f.get('pin') or ''
                if not sid or not re.fullmatch(r'\d{6}', pin): flash('Enter a valid student ID and a 6 digit PIN.', True)
                else: db.ex('REPLACE INTO student_pins(student_id,pin_hash) VALUES(?,?)', [sid, hash_password(pin)]); flash('PIN saved.')
            elif act == 'product':
                n = (f.get('name') or '').strip()
                if n: db.ex('INSERT INTO products(name,price,stock) VALUES(?,?,?)', [n[:120], max(0, float(f.get('price') or 0)), max(0, int(f.get('stock') or 0))]); flash('Product added.')
            elif act == 'paid':
                with db.tx():
                    o = db.q1("SELECT o.*, p.name, s.code FROM orders o JOIN products p ON p.id=o.product_id JOIN students s ON s.id=o.student_id WHERE o.id=? AND o.status='New' FOR UPDATE", [int(f.get('order') or 0)])
                    if o and db.exn('UPDATE products SET stock=stock-? WHERE id=? AND stock>=?', [o['qty'], o['product_id'], o['qty']]):
                        db.ex("UPDATE orders SET status='Paid' WHERE id=?", [o['id']])
                        db.ex("INSERT INTO sales(sold_on,item,qty,amount,buyer,status,created_by,created_at) VALUES(CURDATE(),?,?,?,?,'Paid',?,?)", [o['name'], o['qty'], o['amount'], o['code'], user()['username'], now_s()])
                        flash('Paid. Recorded in Sales.')
                    else: flash('Not enough stock, or already paid.', True)
        except (ValueError, db.DBError): flash('Check the values and try again.', True)
        return redirect('/portal_admin')
    return render('portal_admin.html', 'Student portal', 'portal_admin.php', admin=admin,
                  classes=[dict(c, url=live_room(int(c['id']))) for c in db.q('SELECT id,title,grade FROM online_classes ORDER BY id DESC LIMIT 20')],
                  quizzes=db.q('SELECT q.id,q.title,COALESCE(r.minutes,20) m FROM quizzes q LEFT JOIN quiz_rules r ON r.quiz_id=q.id ORDER BY q.id DESC'),
                  viol=db.q('SELECT s.code,q.title,x.violations FROM quiz_sessions x JOIN students s ON s.id=x.student_id JOIN quizzes q ON q.id=x.quiz_id WHERE x.violations>0 ORDER BY x.id DESC LIMIT 50'),
                  orders=db.q("SELECT o.id,o.qty,o.amount,p.name,s.code FROM orders o JOIN products p ON p.id=o.product_id JOIN students s ON s.id=o.student_id WHERE o.status='New'") if admin else [])


# ---------------- the student portal itself (no staff sign-in) ----------------
@page('portal.php', login=False)
def portal():
    now = now_s()
    me = db.q1('SELECT * FROM students WHERE id=? AND active=1', [session['student']]) if session.get('student') else None
    def go(m='', q=''):
        session['pmsg'] = m; return redirect('/portal' + q)
    if request.method == 'POST':
        f = request.form; act = f.get('action', '')
        if act == 'login':
            code = (f.get('code') or '').strip().upper(); key = 'stu|%s|%s' % (code, request.remote_addr or '')
            if login_attempts(key) >= 5: return go('Too many tries. Wait 15 minutes.')
            r = db.q1('SELECT s.id, p.pin_hash FROM students s JOIN student_pins p ON p.student_id=s.id WHERE s.code=? AND s.active=1', [code])
            if not r or not verify_password(f.get('pin') or '', r['pin_hash']):
                login_attempts(key, True); return go('Wrong student ID or PIN.')
            login_attempts(key, False); sid = r['id']; session.clear(); session['student'] = sid; return go()
        if not me: return go('Please sign in.')
        if act == 'logout': session.pop('student', None); return go()
        if act == 'order':
            p = db.q1('SELECT * FROM products WHERE id=?', [int(f.get('product') or 0)]); n = max(1, min(20, int(f.get('qty') or 1)))
            if not p or p['stock'] < n: return go('Not enough in stock.')
            # v20 fix: reserve the stock with the order so two students cannot oversell it
            with db.tx():
                cur = db.val('SELECT stock FROM products WHERE id=? FOR UPDATE', [p['id']])
                if cur is None or cur < n: return go('Not enough in stock.')
                db.ex('INSERT INTO orders(student_id,product_id,qty,amount,created_at) VALUES(?,?,?,?,?)', [me['id'], p['id'], n, n * float(p['price']), now])
                db.ex('UPDATE products SET stock=stock-? WHERE id=?', [n, p['id']])
            return go('Order placed. Pay and collect at the school.')
        qid = int(f.get('quiz') or 0)
        s = db.q1('SELECT qs.*, COALESCE(r.minutes,20) minutes FROM quiz_sessions qs LEFT JOIN quiz_rules r ON r.quiz_id=qs.quiz_id WHERE qs.quiz_id=? AND qs.student_id=? AND qs.finished_at IS NULL', [qid, me['id']])
        if act == 'flag':
            if s: db.ex('UPDATE quiz_sessions SET violations=violations+1 WHERE id=?', [s['id']])
            return Response('ok')
        if act == 'submit' and s:
            if not db.exn('UPDATE quiz_sessions SET finished_at=? WHERE id=? AND finished_at IS NULL', [now, s['id']]): return go()   # a double submit cannot record two results
            end = ts(s['started_at']) + s['minutes'] * 60
            close = db.val('SELECT closes_at FROM exam_windows WHERE quiz_id=?', [qid])
            if close: end = min(end, ts(close))
            late = time.time() > end + 30
            qs = db.q('SELECT id, correct FROM quiz_questions WHERE quiz_id=?', [qid]); score = 0
            for q in qs:
                if not late and f.get('a[%d]' % q['id'], '') == q['correct']: score += 1
            total = len(qs)
            for w in db.q('SELECT * FROM written_questions WHERE quiz_id=?', [qid]):
                a = '' if late else (f.get('w[%d]' % w['id']) or '').strip()[:5000]; total += w['points']
                # A model answer means automatic marking; without one the teacher marks it.
                pts = 0 if a == '' else (None if w['answer'] == '' else (w['points'] if a.lower() == w['answer'].lower() else 0))
                db.ex('REPLACE INTO written_answers(question_id,student_id,answer,score) VALUES(?,?,?,?)', [w['id'], me['id'], a, pts]); score += int(pts or 0)
            db.ex('INSERT INTO quiz_attempts(quiz_id,student_id,score,total,taken_at,taken_by) VALUES(?,?,?,?,?,?)', [qid, me['id'], score, total, now, 'portal'])
            return go('Time was over, so no answers were counted.' if late else 'Submitted. Score so far: %d / %d (essays are marked by your teacher).' % (score, total))
        return go()
    take = int(request.args.get('take') or 0) if request.args.get('take', '').isdigit() else 0
    sess = quiz = None
    if me and take:
        quiz = db.q1("SELECT q.*, COALESCE(r.minutes,20) minutes FROM quizzes q LEFT JOIN quiz_rules r ON r.quiz_id=q.id WHERE q.id=? AND q.status='Published' AND (q.grade='' OR q.grade=?) AND NOT EXISTS(SELECT 1 FROM exam_windows w WHERE w.quiz_id=q.id AND (? < w.opens_at OR ? >= w.closes_at))", [take, me['grade'], now, now])
        if not quiz: return go('This quiz is not available.')
        db.ex('INSERT IGNORE INTO quiz_sessions(quiz_id,student_id,started_at) VALUES(?,?,?)', [take, me['id'], now])
        sess = db.q1('SELECT * FROM quiz_sessions WHERE quiz_id=? AND student_id=?', [take, me['id']])
        if sess['finished_at']: return go('You have already taken this quiz.')
    msg = session.pop('pmsg', '')
    ctx = dict(msg=msg, me=me, sess=sess, quiz=quiz, take=take, now=now)
    if me and sess:
        end = ts(sess['started_at']) + quiz['minutes'] * 60
        close = db.val('SELECT closes_at FROM exam_windows WHERE quiz_id=?', [take])
        if close: end = min(end, ts(close))
        ctx['left'] = max(0, int(end - time.time()))
        ctx['qs'] = db.q('SELECT id,question,opt_a,opt_b,opt_c,opt_d FROM quiz_questions WHERE quiz_id=? ORDER BY MD5(CONCAT(id, ?))', [take, sess['id']])
        ctx['wq'] = db.q('SELECT id,question,points FROM written_questions WHERE quiz_id=? ORDER BY id', [take])
    elif me:
        sid = me['id']; g = me['grade']
        defs = {'Attendance': ('SELECT scanned_at, event_type FROM attendance WHERE student_id=? ORDER BY scanned_at DESC LIMIT 10', [sid]),
                'Exam results': ('SELECT x.name, m.subject, m.score, x.max_score FROM marks m JOIN exams x ON x.id=m.exam_id WHERE m.student_id=? ORDER BY x.id DESC LIMIT 30', [sid]),
                'Timetable': ("SELECT ELT(day_no,'Mon','Tue','Wed','Thu','Fri','Sat','Sun') d, start_time, subject, room FROM timetable WHERE grade=? ORDER BY day_no, start_time", [g]),
                'Assignments': ("SELECT due_date, subject, title, details FROM assignments WHERE grade IN ('', ?) ORDER BY id DESC LIMIT 10", [g]),
                'Lessons': ("SELECT title, course, content, video_url FROM lessons WHERE status='Published' AND grade IN ('', ?) ORDER BY id DESC LIMIT 10", [g]),
                'Hostel room': ('SELECT r.room, r.block FROM hostel_allocations a JOIN hostel_rooms r ON r.id=a.room_id WHERE a.student_id=?', [sid])}
        ctx['sections'] = [(t, [['' if v is None else v for v in r.values()] for r in rows]) for t, (sql, p) in defs.items() for rows in [db.q(sql, p)] if rows]
        ctx['fee'] = float(db.val('SELECT COALESCE(SUM(amount),0) FROM fee_invoices WHERE student_id=?', [sid]) or 0) - float(db.val('SELECT COALESCE(SUM(amount),0) FROM fee_payments WHERE student_id=?', [sid]) or 0)
        ctx['marked'] = db.q('SELECT title,image FROM annotations WHERE student_id=? ORDER BY id DESC LIMIT 5', [sid])
        ctx['quizlist'] = db.q("SELECT q.id,q.title,s.finished_at,w.opens_at,w.closes_at,a.score,a.total FROM quizzes q LEFT JOIN exam_windows w ON w.quiz_id=q.id LEFT JOIN quiz_attempts a ON a.quiz_id=q.id AND a.student_id=? AND a.taken_by='portal' LEFT JOIN quiz_sessions s ON s.quiz_id=q.id AND s.student_id=? WHERE q.status='Published' AND (q.grade='' OR q.grade=?)", [sid, sid, g])
        ctx['live'] = [dict(c, url=live_room(int(c['id']))) for c in db.q("SELECT * FROM online_classes WHERE (grade='' OR grade=?) AND (class_date IS NULL OR class_date>=CURDATE()) ORDER BY class_date", [g])]
        ctx['products'] = db.q('SELECT * FROM products WHERE stock>0 ORDER BY name')
    r = make_response(render_template('portal.html', csrf_field=lambda: Markup('<input type="hidden" name="csrf" value="%s">' % csrf()), money=money, **ctx))
    r.headers['Cache-Control'] = 'no-store'; return r


# ---------------- studio, annotate, accounts, rooms ----------------
@page('studio.php')
def studio():
    try: fid = int(request.values.get('id') or 0)
    except ValueError: fid = 0
    form = db.q1('SELECT * FROM studio_forms WHERE id=?', [fid]) if fid else None
    fields = json.loads(form['fields']) if form else []
    if request.method == 'POST':
        f = request.form
        if f.get('action') == 'create':
            t = (f.get('title') or '').strip(); fl = list(dict.fromkeys(x.strip() for x in (f.get('fields') or '').split(',') if x.strip()))
            if not t or not fl: flash('Enter a name and at least one field.', True); return redirect('/studio')
            nid = db.ex('INSERT INTO studio_forms(title,fields) VALUES(?,?)', [t[:120], json.dumps(fl[:20])]); return redirect('/studio?id=%d' % nid)
        if form:
            d = [(f.get('f[%d]' % i) or '').strip()[:500] for i in range(len(fields))]
            db.ex('INSERT INTO studio_records(form_id,data,created_by,created_at) VALUES(?,?,?,NOW())', [fid, json.dumps(d), user()['username']]); flash('Saved.')
        return redirect('/studio?id=%d' % fid)
    rows = [json.loads(r) for r in db.col('SELECT data FROM studio_records WHERE form_id=? ORDER BY id DESC', [fid])] if form else []
    if form and 'csv' in request.args: return csv_response('records.csv', fields, rows)
    return render('studio.html', 'No-code studio', 'studio.php', forms=db.q('SELECT id,title FROM studio_forms ORDER BY title'), form=form, fields=fields, rows=rows, fid=fid)


@page('annotate.php')
def annotate():
    u = user()
    mine = 's.grade IN (SELECT grade FROM teacher_classes WHERE user_id=%d)' % int(u['id']) if u['role'] == 'teacher' else '1=1'
    if request.method == 'POST':
        f = request.form; img = f.get('image') or ''; t = (f.get('title') or '').strip()
        sid = db.val('SELECT id FROM students s WHERE code=? AND active=1 AND ' + mine, [(f.get('code') or '').strip().upper()])
        if not sid or not t or len(img) > 8000000 or not re.fullmatch(r'data:image/jpeg;base64,[A-Za-z0-9+/=]+', img): flash('Check the student ID, title and picture.', True)
        else:
            db.ex('INSERT INTO annotations(student_id,title,image,created_by,created_at) VALUES(?,?,?,?,NOW())', [sid, t[:150], img, u['username']]); flash('Marked work saved.')
        return redirect('/annotate')
    view = int(request.args.get('view') or 0) if request.args.get('view', '').isdigit() else 0
    img = db.val('SELECT a.image FROM annotations a JOIN students s ON s.id=a.student_id WHERE a.id=? AND ' + mine, [view]) if view else None
    return render('annotate.html', 'Mark on work', 'annotate.php', saved=db.q('SELECT a.id,a.title,s.code FROM annotations a JOIN students s ON s.id=a.student_id WHERE ' + mine + ' ORDER BY a.id DESC LIMIT 50'), img=img)


@page('accounts.php', methods=('GET',))
def accounts():
    m = request.args.get('month') if re.fullmatch(r'\d{4}-(0[1-9]|1[0-2])', request.args.get('month') or '') else datetime.now().strftime('%Y-%m')
    def s(sql): return float(db.val(sql, [m]) or 0)
    inc = {'Fees received': s("SELECT SUM(amount) FROM fee_payments WHERE DATE_FORMAT(paid_at,'%Y-%m')=?"), 'Sales paid': s("SELECT SUM(amount) FROM sales WHERE status='Paid' AND DATE_FORMAT(sold_on,'%Y-%m')=?")}
    out = {'Expenses': s("SELECT SUM(amount) FROM expenses WHERE DATE_FORMAT(spent_on,'%Y-%m')=?"), 'Payroll paid': s("SELECT SUM(basic+allowances-deductions) FROM payroll WHERE status='Paid' AND pay_month=?")}
    return render('accounts.html', 'Accounts', 'accounts.php', m=m, groups={'Income': inc, 'Spending': out}, net=sum(inc.values()) - sum(out.values()))


@page('rooms.php')
def rooms():
    if request.method == 'POST':
        f = request.form
        if f.get('remove'):
            db.ex('DELETE FROM hostel_allocations WHERE student_id=?', [int(f['remove'])]); flash('Removed.'); return redirect('/rooms')
        sid = db.val('SELECT id FROM students WHERE code=? AND active=1', [(f.get('code') or '').strip().upper()]); room = int(f.get('room') or 0)
        with db.tx():
            cap = db.val('SELECT capacity FROM hostel_rooms WHERE id=? FOR UPDATE', [room])
            if sid and cap is not None and db.val('SELECT COUNT(*) FROM hostel_allocations WHERE room_id=? AND student_id<>?', [room, sid]) < cap:
                db.ex('REPLACE INTO hostel_allocations(student_id,room_id) VALUES(?,?)', [sid, room]); flash('Bed assigned.')
            else: flash('Unknown student, or the room is full.', True)
        return redirect('/rooms')
    return render('rooms.html', 'Room allocation', 'rooms.php',
                  rooms=db.q('SELECT r.id,r.room,r.capacity,COUNT(a.student_id) used FROM hostel_rooms r LEFT JOIN hostel_allocations a ON a.room_id=r.id GROUP BY r.id,r.room,r.capacity'),
                  allocs=db.q('SELECT s.id,s.code,s.full_name,r.room FROM hostel_allocations a JOIN students s ON s.id=a.student_id JOIN hostel_rooms r ON r.id=a.room_id ORDER BY r.room'))
