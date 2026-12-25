"""Exams and gradebook, report cards, timetable, notices, transport."""
import re
from urllib.parse import quote
from flask import request, redirect, Response

from ..web import page, render, user, flash, csv_response, money
from .. import db
from ..cfg import cfg
from ..messaging import send_sms, send_email
from ..phpcompat import valid_date, today, now_s, grade_letter, normalize_phone, trim_zeros as num
from .. import academic_core as AC


def exam_ranking(exam_id):
    mx = float(db.val('SELECT max_score FROM exams WHERE id=?', [exam_id]) or 0)
    if mx <= 0: return {}
    rows = {}
    for r in db.q('SELECT s.id, s.full_name, s.code, SUM(m.score) AS total, COUNT(*) AS n FROM marks m JOIN students s ON s.id=m.student_id WHERE m.exam_id=? GROUP BY s.id, s.full_name, s.code', [exam_id]):
        rows[int(r['id'])] = {'name': r['full_name'], 'code': r['code'], 'total': float(r['total']), 'n': int(r['n']), 'pct': float(r['total']) / (int(r['n']) * mx) * 100}
    ordered = dict(sorted(rows.items(), key=lambda kv: -kv[1]['pct']))
    rank = 0; prev = None
    for i, (k, r) in enumerate(ordered.items(), 1):
        if prev is None or abs(r['pct'] - prev) > 0.0001: rank = i
        prev = r['pct']; r['rank'] = rank
    return ordered


def _grades():
    return db.col("SELECT DISTINCT grade FROM students WHERE active=1 AND grade<>'' ORDER BY grade")


@page('exams.php')
def exams():
    grades = _grades()
    exam_id = int(request.values.get('exam') or 0); subject = (request.values.get('subject') or '').strip()
    if request.method == 'POST':
        f = request.form; act = f.get('action', ''); go = '/exams' + ('?exam=%d' % exam_id if exam_id else '')
        try:
            if act == 'create':
                name = (f.get('name') or '').strip(); date = (f.get('date') or '').strip()
                try: mx = float(f.get('max') or 100)
                except ValueError: mx = 0
                if not name: raise ValueError('Enter the exam name.')
                if date and not valid_date(date): raise ValueError('Enter a valid date.')
                if mx <= 0 or mx > 10000: raise ValueError('The maximum score must be above zero.')
                nid = db.ex('INSERT INTO exams(name,grade,exam_date,max_score,created_at) VALUES(?,?,?,?,?)', [name[:100], (f.get('grade') or '').strip(), date or None, mx, now_s()])
                go = '/exams?exam=%d' % nid; flash('Exam created. Choose a subject below and enter the marks.')
            elif act == 'delete':
                db.ex('DELETE FROM exams WHERE id=?', [exam_id]); go = '/exams'; flash('Exam and its marks removed.')
            elif act == 'marks':
                ex = db.q1('SELECT * FROM exams WHERE id=?', [exam_id])
                if not ex: raise ValueError('Exam not found.')
                if not subject: raise ValueError('Enter the subject first.')
                subject = subject[:60]; mx = float(ex['max_score']); saved = 0; bad = False
                with db.tx():
                    for key in f:
                        m = re.fullmatch(r'score\[(\d+)\]', key)
                        if not m: continue
                        sid = int(m.group(1)); v = f[key].strip()
                        if not db.val('SELECT COUNT(*) FROM students WHERE id=? AND active=1', [sid]): continue
                        if v == '':
                            db.ex('DELETE FROM marks WHERE exam_id=? AND student_id=? AND subject=?', [exam_id, sid, subject]); continue
                        try: fv = float(v)
                        except ValueError: bad = True; break
                        if fv < 0 or fv > mx: bad = True; break
                        db.ex('INSERT INTO marks(exam_id,student_id,subject,score) VALUES(?,?,?,?) ON DUPLICATE KEY UPDATE score=VALUES(score)', [exam_id, sid, subject, round(fv, 2)]); saved += 1
                    if bad: raise ValueError('Marks must be numbers from 0 to %s. Nothing was saved.' % num(mx))
                flash('Saved %d mark(s) for %s.' % (saved, subject)); go = '/exams?exam=%d&subject=%s' % (exam_id, quote(subject))
        except db.DBError:
            flash('Database error. Nothing was saved.', True)
        except ValueError as x:
            flash(str(x), True)
        return redirect(go)
    lst = db.q('SELECT * FROM exams ORDER BY id DESC LIMIT 100')
    ex = db.q1('SELECT * FROM exams WHERE id=?', [exam_id]) if exam_id else None
    if ex and 'csv' in request.args:
        subs = db.col('SELECT DISTINCT subject FROM marks WHERE exam_id=? ORDER BY subject', [exam_id]); grid = {}
        for r in db.q('SELECT student_id,subject,score FROM marks WHERE exam_id=?', [exam_id]): grid.setdefault(int(r['student_id']), {})[r['subject']] = num(r['score'])
        out = []
        for sid, r in exam_ranking(exam_id).items():
            out.append([r['rank'], r['code'], r['name']] + [grid.get(sid, {}).get(sb, '') for sb in subs] + [num(r['total']), '%s%%' % round(r['pct'], 1), grade_letter(r['pct'])])
        return csv_response('exam-%d.csv' % exam_id, ['Rank', 'ID', 'Student'] + subs + ['Total', 'Average', 'Grade'], out)
    ctx = dict(grades=grades, lst=lst, exam_id=exam_id, ex=ex, subject=subject)
    if ex:
        ctx['mx'] = num(ex['max_score'])
        ctx['subs'] = db.col('SELECT DISTINCT subject FROM marks WHERE exam_id=? ORDER BY subject', [exam_id])
        ctx['students'] = db.q("SELECT id,code,full_name FROM students WHERE active=1 AND (?='' OR grade=?) ORDER BY full_name", [ex['grade'], ex['grade']])
        have = {}
        if subject:
            for r in db.q('SELECT student_id,score FROM marks WHERE exam_id=? AND subject=?', [exam_id, subject]): have[int(r['student_id'])] = num(r['score'])
        ctx['have'] = have
        rk = exam_ranking(exam_id)
        for r in rk.values(): r['total_s'] = num(r['total']); r['letter'] = grade_letter(r['pct'])
        ctx['rank'] = rk
    return render('exams.html', 'Exams and gradebook', 'exams.php', num=num, **ctx)


@page('reportcard.php', rule='/reportcard', methods=('GET',))
def reportcard():
    if not request.args.get('exam'):
        flash('Choose an exam to see its report cards.'); return redirect('/exams')
    exam_id = int(request.args.get('exam') or 0)
    ex = db.q1('SELECT * FROM exams WHERE id=?', [exam_id])
    if not ex: return Response('Exam not found.', 404)
    rank = exam_ranking(exam_id); mx = float(ex['max_score'])
    sv = request.args.get('student', '')
    ids = list(rank) if sv == 'all' else ([int(sv)] if sv.isdigit() and int(sv) in rank else [])
    cards = []
    for sid in ids:
        s = db.q1('SELECT full_name,code,grade FROM students WHERE id=?', [sid]); r = rank[sid]
        marks = [{'subject': m['subject'], 'score': num(m['score']), 'pct': round(float(m['score']) / mx * 100, 1), 'letter': grade_letter(float(m['score']) / mx * 100)}
                 for m in db.q('SELECT subject,score FROM marks WHERE exam_id=? AND student_id=? ORDER BY subject', [exam_id, sid])]
        cards.append({'s': s, 'marks': marks, 'r': r, 'total': num(r['total']), 'outof': num(mx * r['n']), 'pct': round(r['pct'], 1), 'letter': grade_letter(r['pct'])})
    return render('reportcard.html', 'Report cards', 'exams.php', ex=ex, exam_id=exam_id, cards=cards, mx=num(mx), count=len(rank))


def _natkey(s): return [int(t) if t.isdigit() else t.lower() for t in re.split(r'(\d+)', s)]


@page('timetable.php')
def timetable():
    days = {1: 'Monday', 2: 'Tuesday', 3: 'Wednesday', 4: 'Thursday', 5: 'Friday', 6: 'Saturday', 7: 'Sunday'}
    grades = sorted(set(db.col("SELECT DISTINCT grade FROM students WHERE active=1 AND grade<>''") + db.col('SELECT DISTINCT grade FROM timetable')), key=_natkey)
    grade = (request.values.get('grade') or (grades[0] if grades else '')).strip()
    if request.method == 'POST':
        f = request.form; act = f.get('action', '')
        try:
            if act == 'delete': db.ex('DELETE FROM timetable WHERE id=?', [int(f.get('id') or 0)]); flash('Lesson removed.')
            elif act == 'clear': db.ex('DELETE FROM timetable WHERE grade=?', [grade]); flash('Timetable cleared for %s.' % grade)
            else:
                new = (f.get('new_grade') or '').strip()
                if new: grade = new[:30]
                try: day = int(f.get('day') or 0)
                except ValueError: day = 0
                a = f.get('start', ''); b = f.get('end', ''); subject = (f.get('subject') or '').strip(); teacher = (f.get('teacher') or '').strip(); room = (f.get('room') or '').strip()
                if not grade: raise ValueError('Choose or type a class.')
                if day not in days: raise ValueError('Choose a day.')
                if not re.fullmatch(r'\d\d:\d\d', a) or not re.fullmatch(r'\d\d:\d\d', b) or b <= a: raise ValueError('Enter a start time and a later end time.')
                if not subject: raise ValueError('Enter the subject.')
                if db.val('SELECT COUNT(*) FROM timetable WHERE grade=? AND day_no=? AND start_time<? AND end_time>?', [grade, day, b + ':00', a + ':00']):
                    raise ValueError('This class already has a lesson at that time.')
                if teacher:
                    g = db.val('SELECT grade FROM timetable WHERE teacher=? AND day_no=? AND start_time<? AND end_time>? LIMIT 1', [teacher, day, b + ':00', a + ':00'])
                    if g: raise ValueError('%s already teaches %s at that time.' % (teacher, g))
                db.ex('INSERT INTO timetable(grade,day_no,start_time,end_time,subject,teacher,room) VALUES(?,?,?,?,?,?,?)', [grade, day, a + ':00', b + ':00', subject[:60], teacher[:80], room[:30]])
                flash('Lesson added.')
        except db.DBError: flash('Database error. Nothing was saved.', True)
        except ValueError as x: flash(str(x), True)
        return redirect('/timetable?grade=' + quote(grade))
    by = {}
    for r in db.q('SELECT * FROM timetable WHERE grade=? ORDER BY day_no, start_time', [grade]): by.setdefault(int(r['day_no']), []).append(r)
    show = {n: l for n, l in days.items() if n <= 5 or n in by}
    # Phase 4: alternative-slot suggestions for this class + its teachers
    suggest = []
    if request.args.get('suggest') and grade:
        occupied = db.q('SELECT day_no AS day, start_time, end_time, teacher, room FROM timetable WHERE grade=? OR teacher IN '
                        '(SELECT DISTINCT teacher FROM timetable WHERE grade=?)', [grade, grade])
        for d in (1, 2, 3, 4, 5):
            for s in AC.free_slots(occupied, d, start='08:00', end='17:00', step_min=60, min_block=60):
                suggest.append({'day': days[d], **s})
        suggest = suggest[:15]
    return render('timetable.html', 'Timetable', 'timetable.php', days=days, grades=grades, grade=grade, by=by, show=show,
                  suggest=suggest)


@page('notices.php')
def notices():
    grades = _grades()
    if request.method == 'POST':
        f = request.form; act = f.get('action', '')
        try:
            if act == 'delete': db.ex('DELETE FROM notices WHERE id=?', [int(f.get('id') or 0)]); flash('Notice removed.')
            elif act == 'pin': db.ex('UPDATE notices SET pinned=1-pinned WHERE id=?', [int(f.get('id') or 0)]); flash('Notice updated.')
            else:
                title = (f.get('title') or '').strip(); body = (f.get('body') or '').strip(); exp = (f.get('expires') or '').strip()
                aud = f.get('audience') if f.get('audience') in ('all', 'parents', 'staff') else 'all'; gr = (f.get('grade') or '').strip()
                if not title or not body: raise ValueError('Enter a title and the notice text.')
                if exp and not valid_date(exp): raise ValueError('Enter a valid date.')
                db.ex('INSERT INTO notices(title,body,audience,grade,pinned,expires_on,created_by,created_at) VALUES(?,?,?,?,?,?,?,?)', [title[:150], body[:5000], aud, gr, 1 if f.get('pinned') else 0, exp or None, user()['username'], now_s()])
                msg = 'Notice published.'
                if f.get('notify') and aud != 'staff':     # also send it to families by SMS and email
                    text = '%s: %s. %s' % (cfg('school_name'), title, body[:240]); seen = set(); sent = fail = 0
                    for g in db.q("SELECT DISTINCT g.phone, g.email, g.channel FROM guardians g JOIN students s ON s.id=g.student_id WHERE s.active=1 AND (?='' OR s.grade=?)", [gr, gr]):
                        for ch, to in (('sms', g['phone']), ('email', g['email'])):
                            if not to or g['channel'] not in (ch, 'both') or (ch + to) in seen: continue
                            seen.add(ch + to)
                            try:
                                send_sms(to, text) if ch == 'sms' else send_email(to, text, title); sent += 1
                            except Exception: fail += 1
                    msg += ' Sent to %d contact(s)' % sent + (', %d failed (see Settings to test SMS and email).' % fail if fail else '.')
                flash(msg)
        except db.DBError: flash('Database error. Nothing was saved.', True)
        except ValueError as x: flash(str(x), True)
        return redirect('/notices')
    lst = db.q('SELECT * FROM notices ORDER BY pinned DESC, id DESC LIMIT 100')
    for n in lst: n['gone'] = bool(n['expires_on']) and n['expires_on'] < today()
    return render('notices.html', 'Notice board', 'notices.php', grades=grades, lst=lst, aud={'all': 'everyone', 'parents': 'parents', 'staff': 'staff'})


@page('transport.php')
def transport():
    if request.method == 'POST':
        f = request.form; act = f.get('action', '')
        try:
            if act == 'route':
                name = (f.get('name') or '').strip()
                try: fee = float((f.get('fee') or '0').replace(',', ''))
                except ValueError: fee = -1
                if not name: raise ValueError('Enter a route name.')
                if fee < 0 or fee > 99999999: raise ValueError('The fee must be zero or more.')
                db.ex('INSERT INTO routes(name,vehicle,driver,driver_phone,fee) VALUES(?,?,?,?,?)', [name[:60], (f.get('vehicle') or '').strip()[:40], (f.get('driver') or '').strip()[:80], normalize_phone(f.get('driver_phone') or ''), fee])
                flash('Route added.')
            elif act == 'delete_route': db.ex('DELETE FROM routes WHERE id=?', [int(f.get('id') or 0)]); flash('Route removed. Its students are now unassigned.')
            elif act == 'assign':
                sid = int(f.get('student') or 0); rid = int(f.get('route') or 0); r = db.q1('SELECT * FROM routes WHERE id=?', [rid])
                if not r or not db.val('SELECT COUNT(*) FROM students WHERE id=? AND active=1', [sid]): raise ValueError('Choose a student and a route.')
                db.ex('INSERT INTO route_students(student_id,route_id,stop) VALUES(?,?,?) ON DUPLICATE KEY UPDATE route_id=VALUES(route_id),stop=VALUES(stop)', [sid, rid, (f.get('stop') or '').strip()[:80]])
                msg = 'Student assigned.'
                if f.get('bill') and float(r['fee']) > 0:
                    db.ex('INSERT INTO fee_invoices(student_id,structure_id,title,amount,due_date,created_at) VALUES(?,NULL,?,?,NULL,?)', [sid, 'Transport – ' + r['name'], r['fee'], now_s()])
                    msg += ' Transport fee added to the student’s account.'
                flash(msg)
            elif act == 'unassign': db.ex('DELETE FROM route_students WHERE student_id=?', [int(f.get('student') or 0)]); flash('Student removed from the route.')
        except db.DBError: flash('Database error. Nothing was saved.', True)
        except ValueError as x: flash(str(x), True)
        return redirect('/transport')
    routes = db.q('SELECT r.*, (SELECT COUNT(*) FROM route_students rs WHERE rs.route_id=r.id) AS riders FROM routes r ORDER BY r.name')
    riders = {}
    for r in db.q('SELECT rs.route_id, rs.stop, s.id, s.full_name, s.grade FROM route_students rs JOIN students s ON s.id=rs.student_id ORDER BY rs.stop, s.full_name'): riders.setdefault(int(r['route_id']), []).append(r)
    return render('transport.html', 'School transport', 'transport.php', routes=routes, riders=riders, students=db.q('SELECT id,code,full_name FROM students WHERE active=1 ORDER BY full_name'))


# ---------------- v17: course batches ----------------
@page('batches.php')
def batches():
    """Groups of students who study together: intake years, sections, streams."""
    bid = int(request.values.get('id') or 0)
    if request.method == 'POST':
        f = request.form; act = f.get('action', '')
        try:
            if act == 'save':
                name = (f.get('name') or '').strip()
                if not name: raise ValueError('Enter the batch name.')
                sd = (f.get('start_date') or '').strip(); ed = (f.get('end_date') or '').strip()
                if sd and not valid_date(sd): raise ValueError('Enter a valid start date.')
                if ed and not valid_date(ed): raise ValueError('Enter a valid end date.')
                if bid:
                    db.ex('UPDATE batches SET name=?,grade=?,start_date=?,end_date=?,notes=? WHERE id=?',
                          [name[:80], (f.get('grade') or '').strip()[:30], sd or None, ed or None, (f.get('notes') or '').strip()[:255], bid])
                    flash('Batch updated.')
                else:
                    bid = db.ex('INSERT INTO batches(name,grade,start_date,end_date,notes,created_by,created_at) VALUES(?,?,?,?,?,?,?)',
                                [name[:80], (f.get('grade') or '').strip()[:30], sd or None, ed or None, (f.get('notes') or '').strip()[:255], user()['username'], now_s()])
                    flash('Batch created. Now add students to it.')
                return redirect('/batches?id=%d' % bid)
            if act == 'delete':
                db.ex('DELETE FROM batches WHERE id=?', [int(f.get('id') or 0)]); flash('Batch removed. Students keep their records.')
                return redirect('/batches')
            if act == 'add':
                if not bid: raise ValueError('Choose a batch first.')
                n = 0
                # individual picks (checkboxes) or the whole grade at once
                for key in f:
                    m = re.fullmatch(r'add\[(\d+)\]', key)
                    if m and db.val('SELECT COUNT(*) FROM students WHERE id=? AND active=1', [int(m.group(1))]):
                        db.ex('INSERT IGNORE INTO batch_students(batch_id,student_id,added_at) VALUES(?,?,?)', [bid, int(m.group(1)), now_s()]); n += 1
                grade = (f.get('add_grade') or '').strip()
                if grade and bid:
                    for s in db.q('SELECT id FROM students WHERE active=1 AND grade=? AND id NOT IN (SELECT student_id FROM batch_students WHERE batch_id=?)', [grade, bid]):
                        db.ex('INSERT IGNORE INTO batch_students(batch_id,student_id,added_at) VALUES(?,?,?)', [bid, s['id'], now_s()]); n += 1
                flash('%d student(s) added to the batch.' % n if n else 'No new students to add.')
            if act == 'remove':
                db.ex('DELETE FROM batch_students WHERE batch_id=? AND student_id=?', [int(f.get('batch') or 0), int(f.get('student') or 0)])
                flash('Student removed from the batch.')
        except db.DBError:
            flash('Database error. Nothing was saved.', True)
        except ValueError as x:
            flash(str(x), True)
        return redirect('/batches' + ('?id=%d' % bid if bid else ''))
    lst = db.q('SELECT b.*, (SELECT COUNT(*) FROM batch_students bs WHERE bs.batch_id=b.id) AS n FROM batches b ORDER BY b.name')
    edit = db.q1('SELECT * FROM batches WHERE id=?', [bid]) if bid else None
    members = db.q('SELECT s.id, s.code, s.full_name, s.grade, bs.added_at FROM batch_students bs JOIN students s ON s.id=bs.student_id WHERE bs.batch_id=? ORDER BY s.full_name', [bid]) if bid else []
    pool = db.q("SELECT s.id, s.code, s.full_name, s.grade FROM students s WHERE s.active=1 AND s.id NOT IN (SELECT student_id FROM batch_students WHERE batch_id=?) ORDER BY s.full_name LIMIT 300", [bid]) if bid else []
    return render('batches.html', 'Batches', 'batches.php', lst=lst, edit=edit, bid=bid, members=members, pool=pool, grades=_grades())
