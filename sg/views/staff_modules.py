"""Pages with their own logic: timesheets, library, admissions, documents, transcripts, KPI, forum."""
import os, re, secrets, time
from datetime import datetime, timedelta
from flask import request, redirect, Response, send_file, abort

from ..web import page, render, user, flash, csv_response, money, is_https
from .. import cfg as C, db
from ..cfg import cfg
from ..phpcompat import today, now_s, php_date, ts, to_dt, add_months, grade_letter, trim_zeros as num


def _hm(s): s = int(s); return '%dh %02dm' % (s // 3600, (s % 3600) // 60)


@page('timesheets.php')
def timesheets():
    me = user()['username']; is_admin = user()['role'] == 'admin'
    if request.method == 'POST':
        act = request.form.get('action', ''); now = now_s()
        try:
            if act == 'in':
                if db.val('SELECT COUNT(*) FROM staff_time WHERE username=? AND clock_out IS NULL', [me]): raise ValueError('You are already clocked in.')
                db.ex('INSERT INTO staff_time(username,clock_in) VALUES(?,?)', [me, now]); flash('Clocked in at %s.' % php_date('h:i A'))
            elif act == 'out':
                n = db.exn('UPDATE staff_time SET clock_out=? WHERE username=? AND clock_out IS NULL', [now, me])
                flash('Clocked out at %s.' % php_date('h:i A') if n else 'You are not clocked in.', not n)
            elif act == 'delete' and is_admin:
                db.ex('DELETE FROM staff_time WHERE id=?', [int(request.form.get('id') or 0)]); flash('Entry removed.')
        except ValueError as x: flash(str(x), True)
        return redirect('/timesheets')
    month = request.args.get('month') if re.fullmatch(r'\d{4}-\d\d', request.args.get('month') or '') else datetime.now().strftime('%Y-%m')
    frm = month + '-01'; to = add_months(frm, 1).strftime('%Y-%m-%d')
    who = (request.args.get('user') or '').strip() if is_admin else me
    rows = db.q('SELECT * FROM staff_time WHERE clock_in>=? AND clock_in<?' + (' AND username=?' if who else '') + ' ORDER BY clock_in DESC', [frm, to] + ([who] if who else []))
    tot = {}
    for r in rows:
        end = ts(r['clock_out']) if r['clock_out'] else time.time()
        tot[r['username']] = tot.get(r['username'], 0) + max(0, end - ts(r['clock_in']))
        r['dur'] = _hm(ts(r['clock_out']) - ts(r['clock_in'])) if r['clock_out'] else ''
    if 'export' in request.args:
        return csv_response('timesheets-%s.csv' % month, ['Staff', 'Clock in', 'Clock out', 'Hours'],
                            [[r['username'], r['clock_in'], r['clock_out'] or '', round((ts(r['clock_out']) - ts(r['clock_in'])) / 3600, 2) if r['clock_out'] else ''] for r in rows])
    opened = db.val('SELECT clock_in FROM staff_time WHERE username=? AND clock_out IS NULL', [me])
    names = db.col('SELECT username FROM users ORDER BY username') if is_admin else []
    return render('timesheets.html', 'Staff timesheets', 'timesheets.php', rows=rows, tot={k: _hm(v) for k, v in tot.items()}, month=month, who=who, opened=opened, names=names, is_admin=is_admin, month_label=php_date('F Y', frm))


@page('library.php')
def library():
    is_admin = user()['role'] == 'admin'
    if request.method == 'POST':
        f = request.form; act = f.get('action', '')
        try:
            if act == 'book':
                t = (f.get('title') or '').strip()
                if not t: raise ValueError('Enter the book title.')
                try: copies = max(1, int(f.get('copies') or 1))
                except ValueError: copies = 1
                db.ex('INSERT INTO books(title,author,isbn,copies) VALUES(?,?,?,?)', [t[:150], (f.get('author') or '').strip()[:100], (f.get('isbn') or '').strip()[:30], copies]); flash('Book added.')
            elif act == 'issue':
                sid = db.val('SELECT id FROM students WHERE code=? AND active=1', [(f.get('code') or '').strip().upper()])
                if not sid: raise ValueError('Unknown or inactive student ID.')
                bid = int(f.get('book_id') or 0)
                try: days = min(90, max(1, int(f.get('days') or 14)))
                except ValueError: days = 14
                free = int(db.val('SELECT b.copies - (SELECT COUNT(*) FROM book_loans l WHERE l.book_id=b.id AND l.returned_on IS NULL) FROM books b WHERE b.id=?', [bid]) or 0)
                if free < 1: raise ValueError('No copy of that book is available.')
                db.ex('INSERT INTO book_loans(book_id,student_id,issued_on,due_on) VALUES(?,?,?,?)', [bid, sid, today(), (datetime.now() + timedelta(days=days)).strftime('%Y-%m-%d')]); flash('Book issued.')
            elif act == 'return':
                db.ex('UPDATE book_loans SET returned_on=? WHERE id=? AND returned_on IS NULL', [today(), int(f.get('id') or 0)]); flash('Book returned.')
            elif act == 'delete' and is_admin:
                if db.val('SELECT COUNT(*) FROM book_loans WHERE book_id=? AND returned_on IS NULL', [int(f.get('id') or 0)]): raise ValueError('That book is still on loan.')
                db.ex('DELETE FROM books WHERE id=?', [int(f.get('id') or 0)]); flash('Book removed.')
        except db.DBError: flash('Database error. Nothing was saved.', True)
        except ValueError as x: flash(str(x), True)
        return redirect('/library')
    books = db.q('SELECT b.*, b.copies-(SELECT COUNT(*) FROM book_loans l WHERE l.book_id=b.id AND l.returned_on IS NULL) AS free FROM books b ORDER BY b.title')
    loans = db.q('SELECT l.*, b.title, s.full_name, s.code, s.grade FROM book_loans l JOIN books b ON b.id=l.book_id JOIN students s ON s.id=l.student_id WHERE l.returned_on IS NULL ORDER BY l.due_on')
    for l in loans: l['late'] = l['due_on'] < today()
    return render('library.html', 'Library', 'library.php', books=books, loans=loans, is_admin=is_admin)


@page('admissions.php')
def admissions():
    if request.method == 'POST':
        f = request.form; act = f.get('action', ''); aid = int(f.get('id') or 0)
        try:
            if act == 'reject': db.ex("UPDATE applications SET status='Rejected' WHERE id=? AND status='New'", [aid]); flash('Application rejected.')
            elif act == 'delete': db.ex('DELETE FROM applications WHERE id=?', [aid]); flash('Application removed.')
            elif act == 'enroll':
                with db.tx():
                    a = db.q1("SELECT * FROM applications WHERE id=? AND status='New' FOR UPDATE", [aid])
                    if not a: raise ValueError('That application was already handled.')
                    code = 'ADM-%s%s' % (php_date('y'), str(aid).zfill(4))
                    sid = db.ex('INSERT INTO students(code,full_name,grade) VALUES(?,?,?)', [code, a['child_name'], a['grade']])
                    db.ex('INSERT INTO guardians(student_id,name,phone,email,channel) VALUES(?,?,?,?,?)', [sid, a['guardian_name'], a['phone'], a['email'], 'both' if a['email'] else 'sms'])
                    db.ex('INSERT INTO student_profiles(student_id,gender,dob,admitted,address) VALUES(?,?,?,?,?)', [sid, a['gender'], a['dob'], today(), a['address']])
                    db.ex("UPDATE applications SET status='Enrolled', student_id=? WHERE id=?", [sid, aid])
                flash('Enrolled as student %s. No message was sent.' % code)
        except db.DBError: flash('Database error. Nothing was saved.', True)
        except ValueError as x: flash(str(x), True)
        return redirect('/admissions')
    flt = request.args.get('status') if request.args.get('status') in ('New', 'Enrolled', 'Rejected') else ''
    rows = db.q('SELECT * FROM applications' + (' WHERE status=?' if flt else '') + " ORDER BY FIELD(status,'New','Enrolled','Rejected'), id DESC LIMIT 300", [flt] if flt else [])
    url = ('https' if is_https() else 'http') + '://' + (request.host or 'localhost') + '/apply'
    return render('admissions.html', 'Admissions and online applications', 'admissions.php', rows=rows, flt=flt, url=url)


DOC_DIR = os.path.join(C.STORAGE, 'docs')
DOC_OK = re.compile(r'^[a-f0-9]{24}\.[a-z0-9]{2,4}$')


@page('documents.php')
def documents():
    is_admin = user()['role'] == 'admin'
    if request.method == 'POST':
        f = request.form
        try:
            if f.get('action') == 'delete':
                if not is_admin: raise ValueError('Only an admin can delete.')
                did = int(f.get('id') or 0); st = db.val('SELECT `stored` FROM documents WHERE id=?', [did])
                db.ex('DELETE FROM documents WHERE id=?', [did])
                if st and DOC_OK.match(st):
                    try: os.unlink(os.path.join(DOC_DIR, st))
                    except OSError: pass
                flash('Document removed.')
            else:
                u = request.files.get('file'); title = (f.get('title') or '').strip()
                if not u or not u.filename: raise ValueError('Choose a file to upload (max 8 MB).')
                data = u.read()
                if len(data) > 8 * 1024 * 1024: raise ValueError('The file is larger than 8 MB.')
                orig = re.sub(r'[\x00-\x1f/\\]', '', os.path.basename(u.filename))[:150]
                ext = orig.rsplit('.', 1)[-1].lower() if '.' in orig else ''
                if ext not in ('pdf', 'doc', 'docx', 'xls', 'xlsx', 'ppt', 'pptx', 'png', 'jpg', 'jpeg', 'txt', 'csv'): raise ValueError('Allowed files: PDF, Word, Excel, PowerPoint, JPG, PNG, TXT, CSV.')
                try: os.makedirs(DOC_DIR, mode=0o750, exist_ok=True)
                except OSError: raise ValueError('Cannot create storage/docs. Make the storage folder writable.')
                name = secrets.token_hex(12) + '.' + ext
                with open(os.path.join(DOC_DIR, name), 'wb') as fh: fh.write(data)
                import mimetypes
                db.ex('INSERT INTO documents(title,category,`stored`,orig_name,mime,size,admin_only,created_by,created_at) VALUES(?,?,?,?,?,?,?,?,?)',
                      [(title or orig)[:150], (f.get('category') or '').strip()[:40], name, orig, (mimetypes.guess_type(orig)[0] or 'application/octet-stream')[:80], len(data), 1 if (is_admin and f.get('admin_only')) else 0, user()['username'], now_s()])
                flash('Document uploaded.')
        except db.DBError: flash('Database error. Nothing was saved.', True)
        except ValueError as x: flash(str(x), True)
        return redirect('/documents')
    rows = db.q('SELECT * FROM documents' + ('' if is_admin else ' WHERE admin_only=0') + ' ORDER BY id DESC LIMIT 300')
    return render('documents.html', 'Documents', 'documents.php', rows=rows, is_admin=is_admin)


@page('doc_get.php', rule='/doc_get', methods=('GET',))
def doc_get():
    d = db.q1('SELECT * FROM documents WHERE id=?', [int(request.args.get('id') or 0)])
    if not d or (d['admin_only'] and user()['role'] != 'admin') or not DOC_OK.match(d['stored']): return Response('Not found.', 404)
    p = os.path.join(DOC_DIR, d['stored'])
    if not os.path.isfile(p): return Response('The file is missing on the server.', 404)
    r = send_file(p, mimetype='application/octet-stream', as_attachment=True, download_name=re.sub(r'["\r\n]', '', d['orig_name']))
    r.headers['X-Content-Type-Options'] = 'nosniff'; return r


@page('transcripts.php', methods=('GET',))
def transcripts():
    q = (request.args.get('q') or '').strip(); stu = None; cands = []
    if q:
        like = '%' + q.replace('\\', '\\\\').replace('%', '\\%').replace('_', '\\_') + '%'
        cands = db.q('SELECT id,code,full_name,grade FROM students WHERE active=1 AND (code=? OR full_name LIKE ?) ORDER BY full_name LIMIT 20', [q.upper(), like])
        if len(cands) == 1: stu = cands[0]
    elif request.args.get('id', '').isdigit():
        stu = db.q1('SELECT id,code,full_name,grade FROM students WHERE id=? AND active=1', [int(request.args['id'])])
    exams = {}; blocks = []; overall = None
    if stu:
        for r in db.q('SELECT e.id,e.name,e.exam_date,e.max_score,m.subject,m.score FROM marks m JOIN exams e ON e.id=m.exam_id WHERE m.student_id=? ORDER BY e.exam_date, e.id, m.subject', [stu['id']]):
            x = exams.setdefault(r['id'], {'name': r['name'], 'date': r['exam_date'], 'max': float(r['max_score']), 'rows': [], 'sum': 0.0})
            x['rows'].append(r); x['sum'] += float(r['score'])
        pcts = []
        for x in exams.values():
            n = len(x['rows']); pct = x['sum'] / (x['max'] * n) * 100 if x['max'] > 0 and n else 0; pcts.append(pct)
            lines = []
            for r in x['rows']:
                p = float(r['score']) / x['max'] * 100 if x['max'] > 0 else 0
                lines.append({'subject': r['subject'], 'score': num(r['score']), 'max': num(x['max']), 'pct': round(p, 1), 'letter': grade_letter(p)})
            blocks.append({'name': x['name'], 'date': x['date'], 'lines': lines, 'pct': round(pct, 1), 'letter': grade_letter(pct)})
        if pcts:
            a = sum(pcts) / len(pcts); overall = (round(a, 1), grade_letter(a))
    return render('transcripts.html', 'Transcripts', 'transcripts.php', q=q, stu=stu, cands=cands, blocks=blocks, overall=overall)


@page('kpi.php', methods=('GET',))
def kpi():
    is_admin = user()['role'] == 'admin'
    def v(sql, p=(), d=None):
        try: return db.val(sql, p)
        except db.DBError: return d
    total = int(v('SELECT COUNT(*) FROM students WHERE active=1', [], 0) or 0)
    td = today(); d30 = (datetime.now() - timedelta(days=29)).strftime('%Y-%m-%d'); tom = (datetime.now() + timedelta(days=1)).strftime('%Y-%m-%d')
    arr = int(v("SELECT COUNT(DISTINCT student_id) FROM attendance WHERE event_type='in' AND scanned_at>=? AND scanned_at<?", [td, tom], 0) or 0)
    days = int(v("SELECT COUNT(DISTINCT DATE(scanned_at)) FROM attendance WHERE event_type='in' AND scanned_at>=?", [d30], 0) or 0)
    ins = int(v("SELECT COUNT(*) FROM (SELECT DISTINCT student_id, DATE(scanned_at) d FROM attendance WHERE event_type='in' AND scanned_at>=?) x", [d30], 0) or 0)
    avg = '%d%%' % round(100 * ins / (total * days)) if total and days else '–'
    billed = float(v('SELECT COALESCE(SUM(amount),0) FROM fee_invoices', [], 0) or 0); paid = float(v('SELECT COALESCE(SUM(amount),0) FROM fee_payments', [], 0) or 0)
    def n(sql): return int(v(sql, [], 0) or 0)
    kp = [['Students enrolled', total, ''],
          ['Arrived today', '%d of %d' % (arr, total) if total else '–', '%d%% attendance' % round(100 * arr / total) if total else ''],
          ['Average attendance, last 30 days', avg, '%d school day(s) with scans' % days],
          ['Staff on duty now', n('SELECT COUNT(*) FROM staff_time WHERE clock_out IS NULL'), 'from Timesheets'],
          ['Leave requests waiting', n("SELECT COUNT(*) FROM leave_requests WHERE status='pending'"), ''],
          ['Books overdue', n('SELECT COUNT(*) FROM book_loans WHERE returned_on IS NULL AND due_on<CURDATE()'), 'from Library'],
          ['Open helpdesk items', n("SELECT COUNT(*) FROM tickets WHERE status<>'Closed'"), ''],
          ['Events in the next 14 days', n('SELECT COUNT(*) FROM events WHERE event_date>=CURDATE() AND event_date<=DATE_ADD(CURDATE(), INTERVAL 14 DAY)'), ''],
          ['Assignments due this week', n('SELECT COUNT(*) FROM assignments WHERE due_date>=CURDATE() AND due_date<=DATE_ADD(CURDATE(), INTERVAL 7 DAY)'), '']]
    if is_admin:
        kp += [['Fees collected', '%d%%' % round(100 * paid / billed) if billed > 0 else '–', '%s of %s' % (money(paid), money(billed))],
               ['Fees outstanding', money(max(0, billed - paid)), ''],
               ['Spent this month', money(float(v('SELECT COALESCE(SUM(amount),0) FROM expenses WHERE spent_on>=?', [datetime.now().strftime('%Y-%m-01')], 0) or 0)), 'from Expenses'],
               ['New applications', n("SELECT COUNT(*) FROM applications WHERE status='New'"), 'from Admissions'],
               ['Low stock items', n('SELECT COUNT(*) FROM inventory_items WHERE min_qty>0 AND qty<=min_qty'), 'from Inventory']]
    return render('kpi.html', 'KPI dashboard', 'kpi.php', kp=kp)


@page('forum.php')
def forum():
    me = user()['username']; is_admin = user()['role'] == 'admin'
    try: tid = int(request.values.get('id') or 0)
    except ValueError: tid = 0
    if request.method == 'POST':
        f = request.form; act = f.get('action', ''); now = now_s()
        try:
            if act == 'thread':
                t = (f.get('title') or '').strip(); b = (f.get('body') or '').strip()
                if not t or not b: raise ValueError('Enter a title and a first message.')
                k = f.get('kind') if f.get('kind') in ('Community', 'Course') else 'Community'
                nid = db.ex('INSERT INTO forum_threads(title,kind,course,created_by,created_at,last_post_at) VALUES(?,?,?,?,?,?)', [t[:150], k, (f.get('course') or '').strip()[:120], me, now, now])
                db.ex('INSERT INTO forum_posts(thread_id,body,created_by,created_at) VALUES(?,?,?,?)', [nid, b[:5000], me, now]); return redirect('/forum?id=%d' % nid)
            elif act == 'reply':
                b = (f.get('body') or '').strip()
                if not b: raise ValueError('Write a message.')
                if db.val('SELECT locked FROM forum_threads WHERE id=?', [tid]): raise ValueError('This discussion is locked.')
                db.ex('INSERT INTO forum_posts(thread_id,body,created_by,created_at) VALUES(?,?,?,?)', [tid, b[:5000], me, now]); db.ex('UPDATE forum_threads SET last_post_at=? WHERE id=?', [now, tid]); flash('Reply posted.')
            elif act == 'lock' and is_admin: db.ex('UPDATE forum_threads SET locked=1-locked WHERE id=?', [tid]); flash('Updated.')
            elif act == 'delete_thread' and is_admin: db.ex('DELETE FROM forum_threads WHERE id=?', [tid]); flash('Discussion removed.'); return redirect('/forum')
            elif act == 'delete_post' and is_admin: db.ex('DELETE FROM forum_posts WHERE id=? AND thread_id=?', [int(f.get('post') or 0), tid]); flash('Message removed.')
        except db.DBError: flash('Database error. Nothing was saved.', True)
        except ValueError as x: flash(str(x), True)
        return redirect('/forum?id=%d' % tid if tid else '/forum')
    th = None
    if tid:
        th = db.q1('SELECT * FROM forum_threads WHERE id=?', [tid])
        if not th: flash('Discussion not found.', True); return redirect('/forum')
    if th:
        return render('forum_thread.html', th['title'], 'forum.php', th=th, posts=db.q('SELECT * FROM forum_posts WHERE thread_id=? ORDER BY id', [tid]), is_admin=is_admin)
    return render('forum.html', 'Community forum and course discussions', 'forum.php', rows=db.q('SELECT t.*, (SELECT COUNT(*) FROM forum_posts p WHERE p.thread_id=t.id) n FROM forum_threads t ORDER BY last_post_at DESC LIMIT 200'))


# ---------------- OMR bubble sheets and Moodle export (v14) ----------------
@page('omr.php')
def omr():
    """OMR answer-sheet tests: create a sheet, print blank bubble sheets, enter the
    responses read off the sheets, and the score is computed automatically."""
    me = user()['username']; is_admin = user()['role'] == 'admin'
    f = request.form
    if request.method == 'POST':
        act = f.get('action', '')
        try:
            if act == 'create':
                title = (f.get('title') or '').strip()[:120]
                grade = (f.get('grade') or '').strip()[:30]
                nq = max(5, min(60, int(f.get('num_questions') or 30)))
                ch = max(2, min(6, int(f.get('choices') or 4)))
                key = (f.get('answer_key') or '').strip().upper()
                if not title: raise ValueError('Title is required.')
                if len(key) != nq or any(c not in 'ABCDEF'[:ch] for c in key):
                    raise ValueError('The answer key must be exactly %d letters (A-%s).' % (nq, 'ABCDEF'[ch - 1]))
                sid = db.ex('INSERT INTO omr_sheets(title,grade,num_questions,choices,answer_key,created_by,created_at) VALUES(?,?,?,?,?,?,?)',
                            [title, grade, nq, ch, key, me, now_s()])
                flash('Sheet created. Use Print to print one blank sheet per student.')
                return redirect('/omr?print=%d' % sid)
            if act == 'delete' and is_admin:
                db.ex('DELETE FROM omr_sheets WHERE id=?', [int(f.get('id') or 0)]); flash('Sheet removed.')
            elif act == 'score':
                sh = db.q1('SELECT * FROM omr_sheets WHERE id=?', [int(f.get('id') or 0)])
                if not sh: raise ValueError('Sheet not found.')
                code = (f.get('code') or '').strip()[:30]
                resp = (f.get('responses') or '').strip().upper().replace(' ', '')
                if not code: raise ValueError('Student ID is required.')
                if len(resp) != sh['num_questions'] or any(c not in 'ABCDEF'[:sh['choices']] for c in resp):
                    raise ValueError('Enter exactly %d answers, each A-%s (blanks are wrong).' % (sh['num_questions'], 'ABCDEF'[sh['choices'] - 1]))
                st = db.q1('SELECT full_name FROM students WHERE code=?', [code])
                correct = sum(1 for a, b in zip(resp, sh['answer_key']) if a == b)
                db.ex('INSERT INTO omr_results(sheet_id,student_code,student_name,responses,correct,total,entered_by,created_at) VALUES(?,?,?,?,?,?,?,?)',
                      [sh['id'], code, (st or {}).get('full_name', ''), resp, correct, sh['num_questions'], me, now_s()])
                flash('Scored %s: %d / %d (%.0f%%).' % (code, correct, sh['num_questions'], 100.0 * correct / sh['num_questions']))
            elif act == 'delete_result' and is_admin:
                db.ex('DELETE FROM omr_results WHERE id=?', [int(f.get('rid') or 0)])
        except ValueError as x:
            flash(str(x), True)
        except db.DBError:
            flash('Database error. Nothing was saved.', True)
        return redirect('/omr' + ('?score=%d' % int(f.get('id') or 0) if f.get('action') == 'score' else ''))
    print_id = request.args.get('print', '')
    if print_id.isdigit():
        sh = db.q1('SELECT * FROM omr_sheets WHERE id=?', [int(print_id)])
        if sh:
            return render('omr_sheet.html', 'OMR sheet – ' + sh['title'], 'omr.php', sh=sh,
                          students=db.q("SELECT code, full_name FROM students WHERE active=1 AND grade=? ORDER BY full_name", [sh['grade']]) if sh['grade'] else db.q("SELECT code, full_name FROM students WHERE active=1 ORDER BY full_name"))
    score_id = request.args.get('score', '')
    sh = db.q1('SELECT * FROM omr_sheets WHERE id=?', [int(score_id)]) if score_id.isdigit() else None
    sheets = db.q('SELECT s.*, (SELECT COUNT(*) FROM omr_results r WHERE r.sheet_id=s.id) n_results, '
                  '(SELECT COALESCE(AVG(correct),0) FROM omr_results r WHERE r.sheet_id=s.id) avg_correct FROM omr_sheets s ORDER BY s.id DESC')
    results = db.q('SELECT r.*, s.title FROM omr_results r JOIN omr_sheets s ON s.id=r.sheet_id ORDER BY r.id DESC LIMIT 100') if sh else \
              db.q('SELECT r.*, s.title FROM omr_results r JOIN omr_sheets s ON s.id=r.sheet_id ORDER BY r.id DESC LIMIT 100')
    return render('omr.html', 'OMR answer sheets', 'omr.php', sheets=sheets, sheet=sh, results=results, is_admin=is_admin)


@page('moodle.php', methods=('GET',))
def moodle():
    """CSV exports that Moodle imports directly (Upload users / courses / enrolment methods)."""
    kind = request.args.get('export', '')
    if kind == 'users':
        rows = db.q('SELECT username, role FROM users ORDER BY username')
        return csv_response('moodle-users-%s.csv' % today(), ['username', 'firstname', 'lastname', 'role'],
                            [[r['username'], (r['username'] or 'Staff').title().split(' ')[0] if False else r['username'].capitalize(), '.', 'teacher' if r['role'] == 'teacher' else ('manager' if r['role'] != 'admin' else 'admin')] for r in rows])
    if kind == 'courses':
        grades = db.q("SELECT DISTINCT grade FROM students WHERE active=1 AND grade<>'' ORDER BY grade")
        return csv_response('moodle-courses-%s.csv' % today(), ['shortname', 'fullname', 'category'],
                            [[g, g + ' – ' + (cfg('school_name') or 'School'), '1'] for g in [r['grade'] for r in grades]])
    if kind == 'enrol':
        rows = db.q("SELECT s.code, s.full_name, s.grade FROM students s WHERE s.active=1 AND s.grade<>'' ORDER BY s.grade, s.full_name")
        return csv_response('moodle-enrolments-%s.csv' % today(), ['username', 'firstname', 'lastname', 'course1', 'role1'],
                            [[r['code'], r['full_name'].split(' ')[0], ' '.join(r['full_name'].split(' ')[1:]) or '.', r['grade'], 'student'] for r in rows])
    n_users = db.val('SELECT COUNT(*) FROM users') or 0
    n_students = db.val("SELECT COUNT(*) FROM students WHERE active=1 AND grade<>''") or 0
    n_grades = db.val("SELECT COUNT(DISTINCT grade) FROM students WHERE active=1 AND grade<>''") or 0
    return render('moodle.html', 'Moodle export', 'moodle.php', n_users=n_users, n_students=n_students, n_grades=n_grades)
