"""Pages that need no staff sign-in: parent portal (SMS code), online application, blog, signing link."""
import json, os, re, secrets, time, hashlib
from filelock import FileLock
from datetime import datetime, timedelta
from flask import request, redirect, session, Response, render_template, make_response

from ..web import app, page, user, flash, csrf, csrf_ok, verify_password, hash_password, money
from .. import cfg as C, db
from ..cfg import cfg
from ..messaging import send_sms, log_message
from ..phpcompat import normalize_phone, valid_date, valid_email, today, now_s, grade_letter
from .academic import exam_ranking
from .people import fee_summary
from ..phpcompat import trim_zeros as num


def _otp_store(fn):
    """Codes are stored hashed. Limits: 3 codes per phone and 20 per address each hour, 5 guesses per code."""
    f = os.path.join(C.STORAGE, 'parent_otp.json')
    with FileLock(f + '.lock'):
        try: allr = json.load(open(f)) if os.path.isfile(f) else {}
        except ValueError: allr = {}
        now = time.time()
        allr = {k: v for k, v in allr.items() if v.get('start', 0) > now - 3600}
        res = fn(allr)
        with open(f, 'w') as fh: json.dump(allr, fh)
        return res


def _pub(tpl, **kw):
    r = make_response(render_template(tpl, school=cfg('school_name'), csrf_field=lambda: __import__('markupsafe').Markup('<input type="hidden" name="csrf" value="%s">' % csrf()), **kw))
    r.headers['Cache-Control'] = 'no-store'
    return r


@page('parent.php', login=False)
def parent():
    msg = ''
    if request.method == 'POST':
        f = request.form; act = f.get('action', '')
        if act == 'logout':
            session.pop('parent', None); session.pop('otp_phone', None); return redirect('/parent')
        if act == 'send':
            phone = normalize_phone(f.get('phone') or '')
            known = bool(phone) and db.val('SELECT COUNT(*) FROM guardians g JOIN students s ON s.id=g.student_id WHERE g.phone=? AND s.active=1', [phone])
            code = str(secrets.randbelow(900000) + 100000)
            def store(allr):
                ip = 'ip:' + (request.remote_addr or ''); now = time.time()
                p = allr.get(phone, {'start': now, 'sent': 0}); a = allr.get(ip, {'start': now, 'sent': 0})
                if p['sent'] >= 3 or a['sent'] >= 20: return False
                p['sent'] += 1; a['sent'] += 1; allr[ip] = a
                p['hash'] = hash_password(code) if known else ''; p['until'] = now + 300; p['tries'] = 0
                allr[phone] = p; return True
            allowed = _otp_store(store)
            if allowed and known:
                try: send_sms(phone, '%s parent code: %s. Valid for 5 minutes.' % (cfg('school_name'), code))
                except Exception as x: log_message('Parent code SMS failed: %s' % x)
            session['otp_phone'] = phone
            msg = 'If that number is registered, a code has been sent.' if allowed else 'Too many requests. Try again in an hour.'
        if act == 'verify':
            phone = session.get('otp_phone', ''); code = (f.get('code') or '').strip()
            def check(allr):
                p = allr.get(phone)
                if not p or not p.get('hash') or p['until'] < time.time() or p['tries'] >= 5: return False
                allr[phone]['tries'] += 1
                if not verify_password(code, p['hash']): return False
                allr[phone]['hash'] = ''; return True
            if phone and _otp_store(check):
                session.clear(); session['parent'] = phone; return redirect('/parent')
            msg = 'Wrong or expired code.'
    par = session.get('parent', '')
    if par and request.method == 'POST' and request.form.get('action') == 'leave':
        f = request.form
        try: sid = int(f.get('student') or 0)
        except ValueError: sid = 0
        frm = f.get('from', ''); to = f.get('to', ''); why = (f.get('reason') or '').strip()
        own = db.val('SELECT COUNT(*) FROM guardians g JOIN students s ON s.id=g.student_id WHERE g.phone=? AND s.id=? AND s.active=1', [par, sid])
        week = (datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d')
        if not own: msg = 'That student is not linked to your number.'
        elif not valid_date(frm) or not valid_date(to) or to < frm or frm < week or not why: msg = 'Enter a reason and valid dates (not more than a week in the past).'
        elif db.val("SELECT COUNT(*) FROM leave_requests WHERE student_id=? AND status='pending'", [sid]) >= 3: msg = 'There are already 3 requests waiting for this student.'
        else:
            db.ex('INSERT INTO leave_requests(student_id,from_date,to_date,reason,requested_by,created_at) VALUES(?,?,?,?,?,?)', [sid, frm, to, why[:200], par, now_s()])
            msg = 'Leave request sent. The school will approve or reject it.'
    kids = []; notices = []; cards = []
    if par:
        kids = db.q('SELECT DISTINCT s.id, s.full_name, s.grade, s.is_inside FROM students s JOIN guardians g ON g.student_id=s.id WHERE g.phone=? AND s.active=1', [par])
    if kids:
        gr = sorted({k['grade'] for k in kids if k['grade']})
        inn = (' OR grade IN (%s)' % ','.join(['?'] * len(gr))) if gr else ''
        notices = db.q("SELECT title,body,created_at,pinned FROM notices WHERE audience IN ('all','parents') AND (expires_on IS NULL OR expires_on>=?) AND (grade=''%s) ORDER BY pinned DESC, id DESC LIMIT 8" % inn, [today()] + gr)
    days = {1: 'Monday', 2: 'Tuesday', 3: 'Wednesday', 4: 'Thursday', 5: 'Friday', 6: 'Saturday', 7: 'Sunday'}
    for k in kids:
        sid = int(k['id']); fee = fee_summary(sid)
        exs = []
        for x in db.q('SELECT e.id,e.name,e.max_score FROM exams e WHERE e.id IN (SELECT exam_id FROM marks WHERE student_id=?) ORDER BY e.id DESC LIMIT 3', [sid]):
            rk = exam_ranking(int(x['id'])).get(sid)
            exs.append({'name': x['name'], 'rk': rk, 'letter': grade_letter(rk['pct']) if rk else '', 'max': num(x['max_score']),
                        'marks': [{'subject': m['subject'], 'score': num(m['score'])} for m in db.q('SELECT subject,score FROM marks WHERE exam_id=? AND student_id=? ORDER BY subject', [x['id'], sid])]})
        tt = db.q('SELECT day_no,start_time,end_time,subject,teacher,room FROM timetable WHERE grade=? ORDER BY day_no,start_time', [k['grade']]) if k['grade'] else []
        seen_t = set()
        teachers = []
        for t in tt:
            name = (t['teacher'] or '').strip()
            subj = (t['subject'] or '').strip()
            room = (t['room'] or '').strip()
            key = (name, subj)
            if name and key not in seen_t:
                seen_t.add(key)
                teachers.append({'name': name, 'subject': subj, 'room': room})
        cards.append({'k': k, 'sid': sid, 'fee': fee,
                      'att': db.q('SELECT event_type, scanned_at FROM attendance WHERE student_id=? ORDER BY scanned_at DESC LIMIT 20', [sid]),
                      'inv': db.q('SELECT title,amount,due_date FROM fee_invoices WHERE student_id=? ORDER BY id DESC LIMIT 10', [sid]),
                      'pay': db.q('SELECT amount,method,paid_at FROM fee_payments WHERE student_id=? ORDER BY id DESC LIMIT 5', [sid]),
                      'exs': exs, 'tt': [(dl, [t for t in tt if int(t['day_no']) == dn]) for dn, dl in days.items() if any(int(t['day_no']) == dn for t in tt)],
                      'teachers': teachers,
                      'rt': db.q1('SELECT r.name,r.vehicle,r.driver,r.driver_phone,rs.stop FROM route_students rs JOIN routes r ON r.id=rs.route_id WHERE rs.student_id=?', [sid]),
                      'lv': db.q('SELECT from_date,to_date,status,reason FROM leave_requests WHERE student_id=? ORDER BY id DESC LIMIT 5', [sid])})
    return _pub('parent.html', msg=msg, parent=par, otp_phone=session.get('otp_phone'), notices=notices, cards=cards, kids=kids, money=money, today=today(),
                parts=[('att', 'Attendance'), ('lv', 'Request leave'), ('fee', 'Fees'), ('res', 'Exam results'), ('tt', 'Timetable')])


@page('apply.php', login=False)
def apply():
    done = False; err = ''
    try: grades = db.col("SELECT DISTINCT grade FROM students WHERE grade<>'' ORDER BY grade")
    except db.DBError: grades = []
    if request.method == 'POST':
        try:
            f = request.form
            if (f.get('website') or '').strip(): raise ValueError('Could not send.')
            recent = [t for t in session.get('apply_n', []) if t > time.time() - 3600]; session['apply_n'] = recent
            if len(recent) >= 3: raise ValueError('Too many applications from this device. Try again later.')
            def p(k, n): return (f.get(k) or '').strip()[:n]
            child = p('child_name', 120); gu = p('guardian_name', 120); phone = normalize_phone(p('phone', 30)); dob = p('dob', 10)
            if not child or not gu or not phone: raise ValueError('Enter the child name, your name and your phone number.')
            if not re.fullmatch(r'\+?\d{9,15}', phone): raise ValueError('Enter a valid phone number.')
            if dob and not valid_date(dob): raise ValueError('Enter a valid birth date.')
            mail = p('email', 160)
            if mail and not valid_email(mail): raise ValueError('Enter a valid email or leave it empty.')
            g = f.get('gender') if f.get('gender') in ('Female', 'Male') else ''
            db.ex('INSERT INTO applications(child_name,gender,dob,grade,prev_school,guardian_name,phone,email,address,created_at) VALUES(?,?,?,?,?,?,?,?,?,?)',
                  [child, g, dob or None, p('grade', 30), p('prev_school', 120), gu, phone, mail, p('address', 200), now_s()])
            session['apply_n'] = recent + [time.time()]; done = True
        except (ValueError, db.DBError) as x:
            err = str(x) if isinstance(x, ValueError) else 'Could not save the application.'
    return _pub('apply.html', done=done, err=err, grades=grades)


@page('blog.php', login=False, methods=('GET',))
def blog():
    kind = request.args.get('kind') if request.args.get('kind') in ('News', 'Blog') else ''
    try: rows = db.q("SELECT * FROM posts WHERE published='Yes'" + (' AND kind=?' if kind else '') + ' ORDER BY id DESC LIMIT 50', [kind] if kind else [])
    except db.DBError: rows = []
    return _pub('blog.html', rows=rows, kind=kind)


@page('sign.php', login=False)
def sign():
    tok = request.args.get('t', ''); err = ''; done = False; r = None
    if re.fullmatch(r'[a-f0-9]{40}', tok): r = db.q1('SELECT * FROM esign_requests WHERE token=?', [tok])
    if r and r['status'] == 'Pending' and request.method == 'POST':
        try:
            f = request.form
            name = (f.get('typed_name') or '').strip()[:120]; sig = f.get('signature') or ''
            if not name: raise ValueError('Type your full name.')
            if not f.get('agree'): raise ValueError('Tick the box to confirm.')
            if not re.fullmatch(r'data:image/png;base64,[A-Za-z0-9+/=]+', sig) or len(sig) > 300000 or len(sig) < 600: raise ValueError('Draw your signature in the box.')
            if hashlib.sha256(r['body'].encode()).hexdigest() != r['body_hash']: raise ValueError('This document was changed. Ask the school for a new link.')
            n = db.exn("UPDATE esign_requests SET status='Signed', signed_name=?, signature=?, signed_at=?, signed_ip=? WHERE id=? AND status='Pending'", [name, sig, now_s(), (request.remote_addr or '')[:45], r['id']])
            if not n: raise ValueError('This document was already signed.')
            done = True
        except ValueError as x:
            err = str(x)
    return _pub('sign.html', r=r, err=err, done=done)
