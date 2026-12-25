"""Students, profiles, CSV import, ID cards, faces, leave."""
import csv, io, json, random, re
from flask import request, redirect, jsonify, Response

from ..web import app, page, render, user, flash, audit, csrf_ok, save_photo, csv_response
from .. import db
from ..cfg import cfg
from ..scan import face_store, faces
from ..messaging import send_sms, send_email
from ..phpcompat import normalize_phone, valid_email, valid_date, today, now_s, days_ago, grade_letter
from ..web import money


def fee_summary(student_id):
    c = float(db.val('SELECT COALESCE(SUM(amount),0) FROM fee_invoices WHERE student_id=?', [student_id]) or 0)
    p = float(db.val('SELECT COALESCE(SUM(amount),0) FROM fee_payments WHERE student_id=?', [student_id]) or 0)
    return {'charged': c, 'paid': p, 'balance': c - p}


@page('students.php')
def students():
    f = request.form
    if request.method == 'POST':
        act = f.get('action', '')
        back = '/students' + ('?id=%d' % int(f['id']) if f.get('id', '').isdigit() and int(f['id']) else '')
        try:
            if act == 'toggle':
                db.ex('UPDATE students SET active=1-active WHERE id=?', [int(f['id'])]); flash('Student updated.')
                return redirect('/students')
            if act == 'save':
                sid = int(f.get('id') or 0)
                name = (f.get('full_name') or '').strip(); grade = (f.get('grade') or '').strip(); code = (f.get('code') or '').strip().upper()
                if name == '': raise ValueError('Enter the student’s name.')
                if code == '': code = 'STU-%d' % random.randint(100000, 999999)
                if not re.fullmatch(r'[A-Z0-9-]{3,30}', code): raise ValueError('The ID may use letters, numbers and dashes only (3 to 30 characters).')
                photo = save_photo(request.files.get('photo'))
                guardians = []
                for n in (1, 2):
                    gn = (f.get('g%d_name' % n) or '').strip(); gp = normalize_phone(f.get('g%d_phone' % n) or ''); ge = (f.get('g%d_email' % n) or '').strip(); gc = f.get('g%d_channel' % n) or 'sms'
                    if gn == '' and gp == '' and ge == '': continue
                    if ge != '' and not valid_email(ge): raise ValueError('Guardian %d email is not valid.' % n)
                    if gc not in ('sms', 'email', 'both'): gc = 'sms'
                    guardians.append((gn, gp, ge, gc))
                with db.tx():
                    if sid:
                        db.ex('UPDATE students SET code=?,full_name=?,grade=? WHERE id=?', [code, name, grade, sid])
                        if photo: db.ex('UPDATE students SET photo=? WHERE id=?', [photo, sid])
                    else:
                        sid = db.ex('INSERT INTO students(code,full_name,grade,photo) VALUES(?,?,?,?)', [code, name, grade, photo])
                    db.ex('DELETE FROM guardians WHERE student_id=?', [sid])
                    for gn, gp, ge, gc in guardians:
                        db.ex('INSERT INTO guardians(student_id,name,phone,email,channel) VALUES(?,?,?,?,?)', [sid, gn, gp, ge, gc])
                msg = 'Student saved.'; err = False
                try:
                    samples = json.loads(f.get('face_samples') or '')
                except ValueError:
                    samples = None
                if isinstance(samples, list) and len(samples) == 3 and f.get('face_consent'):
                    if face_store(code, samples): msg += ' Face registered.'
                    else: msg += ' Face was not saved.'; err = True
                if not f.get('id') or not int(f.get('id') or 0):   # new student: tell the family
                    text = '%s: %s has been registered. Student ID: %s.' % (cfg('school_name'), name, code)
                    sent = 0
                    for g in db.q('SELECT * FROM guardians WHERE student_id=?', [sid]):
                        for ch, to in (('sms', g['phone']), ('email', g['email'])):
                            if not to or g['channel'] not in (ch, 'both'): continue
                            try:
                                send_sms(to, text) if ch == 'sms' else send_email(to, text); sent += 1
                            except Exception as x:
                                msg += ' %s to family failed: %s' % (ch, x); err = True
                    msg += ' Messages sent: %d.' % sent
                flash(msg, err); return redirect('/students')
        except db.IntegrityError:
            flash('That student ID is already used.'); return redirect(back)
        except db.DBError:
            flash('Database error. Nothing was saved.'); return redirect(back)
        except ValueError as ex:
            flash(str(ex)); return redirect(back)
    edit = None; gs = []
    if request.args.get('id', '').isdigit():
        edit = db.q1('SELECT * FROM students WHERE id=?', [int(request.args['id'])])
        if edit: gs = db.q('SELECT * FROM guardians WHERE student_id=? ORDER BY id LIMIT 2', [edit['id']])
    q = (request.args.get('q') or '').strip()
    grade = (request.args.get('grade') or '').strip()
    grades = db.col("SELECT DISTINCT grade FROM students WHERE grade<>'' ORDER BY grade")
    try:
        pg = max(1, int(request.args.get('page', 1)))
    except ValueError:
        pg = 1
    per = 50
    where = "WHERE (s.full_name LIKE ? OR s.code LIKE ?) AND (?='' OR s.grade=?)"
    params = ['%' + q + '%', '%' + q + '%', grade, grade]
    total = int(db.val('SELECT COUNT(*) FROM students s ' + where, params) or 0)
    pages = max(1, (total + per - 1) // per)
    lst = db.q('SELECT s.*,(SELECT COUNT(*) FROM guardians g WHERE g.student_id=s.id) AS gc FROM students s ' +
               where + ' ORDER BY s.full_name LIMIT ? OFFSET ?', params + [per, (pg - 1) * per])
    if 'export' in request.args:
        # export ALL matching students (not just the current page)
        allr = db.q('SELECT s.* FROM students s ' + where + ' ORDER BY s.full_name', params)
        rows = []
        for r in allr:
            g = db.q1('SELECT name,phone,email FROM guardians WHERE student_id=? ORDER BY id LIMIT 1', [r['id']]) or {'name': '', 'phone': '', 'email': ''}
            rows.append([r['code'], r['full_name'], r['grade'], 'active' if r['active'] else 'inactive', g['name'], g['phone'], g['email']])
        return csv_response('students-%s.csv' % today(), ['code', 'full_name', 'grade', 'status', 'guardian_name', 'guardian_phone', 'guardian_email'], rows)
    return render('students.html', 'Students', 'students.php', edit=edit, gs=gs, lst=lst, q=q, grade=grade,
                  grades=grades, pg=pg, pages=pages, total=total)


@page('student.php', rule='/student', methods=('GET', 'POST'))
def student():
    if not request.values.get('id'):          # opened from a menu: pick a record first
        flash('Choose a student first.'); return redirect('/students')
    sid = int(request.values.get('id') or 0)
    s = db.q1('SELECT * FROM students WHERE id=?', [sid])
    if not s: return Response('Student not found.', 404)
    me = '/student?id=%d' % sid
    if request.method == 'POST':
        act = request.form.get('action', '')
        try:
            if act == 'profile':
                gender = request.form.get('gender') if request.form.get('gender') in ('male', 'female') else ''
                dob = (request.form.get('dob') or '').strip(); adm = (request.form.get('admitted') or '').strip()
                if (dob and not valid_date(dob)) or (adm and not valid_date(adm)): raise ValueError('Enter valid dates.')
                db.ex('INSERT INTO student_profiles(student_id,gender,dob,admitted,address,medical) VALUES(?,?,?,?,?,?) ON DUPLICATE KEY UPDATE gender=VALUES(gender),dob=VALUES(dob),admitted=VALUES(admitted),address=VALUES(address),medical=VALUES(medical)',
                      [sid, gender, dob or None, adm or None, (request.form.get('address') or '').strip()[:200], (request.form.get('medical') or '').strip()[:255]])
                flash('Profile saved.')
            elif act == 'cred_add':
                kind = request.form.get('kind') if request.form.get('kind') in ('fingerprint', 'rfid', 'nfc', 'other') else 'other'
                v = re.sub(r'\s+', '', request.form.get('value') or '').upper()
                if not re.fullmatch(r'[A-Z0-9:_-]{1,60}', v): raise ValueError('The ID may use letters, numbers, colons, dashes and underscores (up to 60).')
                if db.val('SELECT COUNT(*) FROM students WHERE code=?', [v]): raise ValueError('That value is already a student ID.')
                db.ex('INSERT INTO credentials(student_id,kind,value) VALUES(?,?,?)', [sid, kind, v])
                flash('Credential added. Scanning it now records this student.')
            elif act == 'cred_del':
                db.ex('DELETE FROM credentials WHERE id=? AND student_id=?', [int(request.form.get('cid') or 0), sid]); flash('Credential removed.')
        except db.IntegrityError:
            flash('That ID is already registered to a student.', True)
        except db.DBError:
            flash('Database error. Nothing was saved.', True)
        except ValueError as ex:
            flash(str(ex), True)
        return redirect(me)
    pf = db.q1('SELECT * FROM student_profiles WHERE student_id=?', [sid]) or {}
    guard = db.q('SELECT * FROM guardians WHERE student_id=? ORDER BY id', [sid])
    creds = db.q('SELECT * FROM credentials WHERE student_id=? ORDER BY id', [sid])
    att = db.q('SELECT event_type,scanned_at,device FROM attendance WHERE student_id=? ORDER BY id DESC LIMIT 15', [sid])
    since = days_ago(30) + ' 00:00:00'
    days = int(db.val("SELECT COUNT(DISTINCT DATE(scanned_at)) FROM attendance WHERE student_id=? AND event_type='in' AND scanned_at>=?", [sid, since]) or 0)
    opened = int(db.val("SELECT COUNT(DISTINCT DATE(scanned_at)) FROM attendance WHERE event_type='in' AND scanned_at>=?", [since]) or 0)
    leaves = db.q('SELECT * FROM leaves WHERE student_id=? ORDER BY from_date DESC LIMIT 5', [sid])
    fee = fee_summary(sid)
    exams = db.q('SELECT e.id,e.name,e.max_score,SUM(m.score) AS total,COUNT(*) AS n FROM marks m JOIN exams e ON e.id=m.exam_id WHERE m.student_id=? GROUP BY e.id,e.name,e.max_score ORDER BY e.id DESC LIMIT 5', [sid])
    for x in exams:
        x['pct'] = float(x['total']) / (int(x['n']) * float(x['max_score'])) * 100 if x['n'] and x['max_score'] else 0
        x['letter'] = grade_letter(x['pct'])
    route = db.q1('SELECT r.name,r.vehicle,r.driver,r.driver_phone,rs.stop FROM route_students rs JOIN routes r ON r.id=rs.route_id WHERE rs.student_id=?', [sid])
    return render('student.html', s['full_name'], 'students.php', s=s, sid=sid, pf=pf, guard=guard, creds=creds, att=att, days=days, opened=opened,
                  leaves=leaves, fee=fee, exams=exams, route=route)


@page('import.php', rule='/import')
def import_csv():
    report = None
    if request.method == 'POST':
        f = request.files.get('csv'); raw = f.read() if f else b''
        if not f or not raw or len(raw) > 2 * 1024 * 1024:
            flash('Choose a CSV file under 2 MB.', True); return redirect('/import')
        rd = csv.reader(io.StringIO(raw.decode('utf-8-sig', errors='replace')))
        head = next(rd, [])
        mp = {h.strip().lower(): i for i, h in enumerate(head)}
        if 'full_name' not in mp and 'name' in mp: mp['full_name'] = mp['name']
        if 'full_name' not in mp:
            flash('The first row must contain a full_name column. See the example below.', True); return redirect('/import')
        def get(r, k): return r[mp[k]].strip() if k in mp and mp[k] < len(r) else ''
        ok = 0; skip = []; n = 1
        for r in rd:
            if n >= 2001: break
            n += 1
            if len(r) == 1 and not r[0].strip(): continue
            name = get(r, 'full_name'); code = get(r, 'code').upper(); grade = get(r, 'grade')
            gn = get(r, 'guardian_name'); gp = normalize_phone(get(r, 'guardian_phone')); ge = get(r, 'guardian_email')
            gc = get(r, 'channel')
            if gc not in ('sms', 'email', 'both'): gc = 'email' if (gp == '' and ge != '') else 'sms'
            if name == '': skip.append('Row %d: no name' % n); continue
            if code == '': code = 'STU-%d' % random.randint(100000, 999999)
            if not re.fullmatch(r'[A-Z0-9-]{3,30}', code): skip.append('Row %d: bad ID "%s"' % (n, code)); continue
            if ge != '' and not valid_email(ge): skip.append('Row %d: bad email' % n); continue
            try:
                with db.tx():
                    sid = db.ex('INSERT INTO students(code,full_name,grade) VALUES(?,?,?)', [code, name[:120], grade[:30]])
                    if gn or gp or ge:
                        db.ex('INSERT INTO guardians(student_id,name,phone,email,channel) VALUES(?,?,?,?,?)', [sid, gn[:120], gp, ge, gc])
                ok += 1
            except db.IntegrityError:
                skip.append('Row %d: ID %s already exists' % (n, code))
            except db.DBError:
                skip.append('Row %d: could not be saved' % n)
        report = {'ok': ok, 'skip': skip}
    return render('import.html', 'Import students', 'students.php', report=report)


@page('cards.php', methods=('GET',))
def cards():
    grade = (request.args.get('grade') or '').strip()
    lst = db.q("SELECT code,full_name,grade,photo FROM students WHERE active=1 AND (?='' OR grade=?) ORDER BY grade,full_name", [grade, grade])
    grades = db.col("SELECT DISTINCT grade FROM students WHERE active=1 AND grade<>'' ORDER BY grade")
    return render('cards.html', 'ID cards', 'cards.php', lst=lst, grades=grades, grade=grade)


@page('face.php', methods=('GET', 'POST'))
def face():
    if 'list' in request.args:
        allf = faces()
        out = {s['code']: allf[s['code']] for s in db.q('SELECT code FROM students WHERE active=1') if s['code'] in allf}
        r = jsonify({'ok': True, 'faces': out}); r.headers['Cache-Control'] = 'no-store'; return r
    if request.method == 'POST':
        if not csrf_ok(request.headers.get('X-CSRF-Token', '')):
            return jsonify({'ok': False, 'error': 'Session expired. Reload the page.'})
        inp = request.get_json(silent=True) or {}
        code = str(inp.get('code') or '').strip().upper()
        if not db.val('SELECT COUNT(*) FROM students WHERE code=?', [code]): return jsonify({'ok': False, 'error': 'Unknown student ID.'})
        samples = inp.get('samples') or []
        if samples:
            if not inp.get('consent'): return jsonify({'ok': False, 'error': 'Parental consent is required.'})
            if len(samples) != 3: return jsonify({'ok': False, 'error': 'Three samples are needed.'})
            for d in samples:
                if not isinstance(d, list) or len(d) != 128: return jsonify({'ok': False, 'error': 'Bad face data.'})
        audit(('face registered ' if samples else 'face deleted ') + code)
        return jsonify({'ok': True} if face_store(code, samples or None) else {'ok': False, 'error': 'Cannot write to the storage folder.'})
    students = db.q('SELECT code,full_name FROM students WHERE active=1 ORDER BY full_name')
    return render('face.html', 'Face registration', 'face.php', students=students, have=faces())


@page('leave.php')
def leave():
    if request.method == 'POST':
        f = request.form; act = f.get('action', '')
        if act in ('approve', 'reject'):
            r = db.q1("SELECT * FROM leave_requests WHERE id=? AND status='pending'", [int(f.get('id') or 0)])
            if r:
                try:
                    with db.tx():
                        if act == 'approve':
                            db.ex('INSERT INTO leaves(student_id,from_date,to_date,reason,approved_by) VALUES(?,?,?,?,?)', [r['student_id'], r['from_date'], r['to_date'], r['reason'], user()['username']])
                        db.ex('UPDATE leave_requests SET status=?,decided_by=? WHERE id=?', ['approved' if act == 'approve' else 'rejected', user()['username'], r['id']])
                    flash('Leave approved.' if act == 'approve' else 'Request rejected.')
                except db.DBError:
                    flash('Could not save the decision.', True)
        elif act == 'delete':
            db.ex('DELETE FROM leaves WHERE id=?', [int(f.get('id') or 0)]); flash('Leave removed.')
        else:
            frm = f.get('from', ''); to = f.get('to', ''); why = (f.get('reason') or '').strip()
            if re.fullmatch(r'\d{4}-\d\d-\d\d', frm) and re.fullmatch(r'\d{4}-\d\d-\d\d', to) and to >= frm and why:
                db.ex('INSERT INTO leaves(student_id,from_date,to_date,reason,approved_by) VALUES(?,?,?,?,?)', [int(f.get('student') or 0), frm, to, why[:200], user()['username']])
                flash('Leave saved.')
            else:
                flash('Enter a reason and valid dates.', True)
        return redirect('/leave')
    students = db.q('SELECT id,code,full_name FROM students WHERE active=1 ORDER BY full_name')
    lst = db.q('SELECT l.*, s.full_name, s.code FROM leaves l JOIN students s ON s.id=l.student_id ORDER BY l.from_date DESC LIMIT 200')
    reqs = db.q("SELECT r.*, s.full_name, s.code FROM leave_requests r JOIN students s ON s.id=r.student_id WHERE r.status='pending' ORDER BY r.created_at")
    done = db.q("SELECT r.*, s.full_name FROM leave_requests r JOIN students s ON s.id=r.student_id WHERE r.status<>'pending' ORDER BY r.id DESC LIMIT 10")
    return render('leave.html', 'Student leave', 'leave.php', students=students, lst=lst, reqs=reqs, done=done)
