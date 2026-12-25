"""Polls, quizzes, e-signature requests, email campaigns, WhatsApp links."""
import hashlib, re, secrets
from urllib.parse import quote
from flask import request, redirect

from ..web import page, render, user, flash, is_https
from .. import db
from ..cfg import cfg
from ..messaging import send_email
from ..phpcompat import now_s, normalize_phone, valid_email


def _grades():
    return db.col("SELECT DISTINCT grade FROM students WHERE active=1 AND grade<>'' ORDER BY grade")


@page('polls.php')
def polls():
    me = user()['username']; is_admin = user()['role'] == 'admin'
    if request.method == 'POST':
        f = request.form; act = f.get('action', ''); pid = int(f.get('id') or 0); now = now_s()
        try:
            if act == 'create':
                q = (f.get('question') or '').strip()
                if not q: raise ValueError('Enter the question.')
                kind = 'Survey' if f.get('kind') == 'Survey' else 'Poll'
                opts = [l.strip()[:150] for l in re.split(r'\r\n|\r|\n', f.get('options') or '') if l.strip()]
                if kind == 'Poll' and len(opts) < 2: raise ValueError('A poll needs at least two options, one per line.')
                with db.tx():
                    nid = db.ex('INSERT INTO polls(question,kind,created_by,created_at) VALUES(?,?,?,?)', [q[:250], kind, me, now])
                    if kind == 'Poll':
                        for o in opts[:12]: db.ex('INSERT INTO poll_options(poll_id,label) VALUES(?,?)', [nid, o])
                flash(kind + ' created.')
            elif act == 'vote':
                p = db.q1('SELECT * FROM polls WHERE id=?', [pid])
                if not p or p['status'] != 'Open': raise ValueError('This one is closed.')
                if p['kind'] == 'Poll':
                    o = int(f.get('option') or 0)
                    if not db.val('SELECT COUNT(*) FROM poll_options WHERE id=? AND poll_id=?', [o, pid]): raise ValueError('Choose an option.')
                    db.ex('INSERT INTO poll_votes(poll_id,option_id,voter,created_at) VALUES(?,?,?,?)', [pid, o, me, now])
                else:
                    a = (f.get('answer') or '').strip()
                    if not a: raise ValueError('Write your answer.')
                    db.ex('INSERT INTO poll_votes(poll_id,answer_text,voter,created_at) VALUES(?,?,?,?)', [pid, a[:1000], me, now])
                flash('Thank you, your answer is saved.')
            elif act == 'close' and (is_admin or db.val('SELECT created_by FROM polls WHERE id=?', [pid]) == me):
                db.ex("UPDATE polls SET status=IF(status='Open','Closed','Open') WHERE id=?", [pid]); flash('Updated.')
            elif act == 'delete' and is_admin:
                db.ex('DELETE FROM polls WHERE id=?', [pid]); flash('Removed.')
        except db.IntegrityError: flash('You already answered this.', True)
        except db.DBError as x: flash('Database error. Nothing was saved.', True)
        except ValueError as x: flash(str(x), True)
        return redirect('/polls')
    lst = db.q('SELECT * FROM polls ORDER BY id DESC LIMIT 100')
    for p in lst:
        p['done'] = bool(db.val('SELECT COUNT(*) FROM poll_votes WHERE poll_id=? AND voter=?', [p['id'], me]))
        p['total'] = int(db.val('SELECT COUNT(*) FROM poll_votes WHERE poll_id=?', [p['id']]))
        if p['kind'] == 'Poll':
            p['opts'] = db.q('SELECT o.*, (SELECT COUNT(*) FROM poll_votes v WHERE v.option_id=o.id) n FROM poll_options o WHERE poll_id=? ORDER BY id', [p['id']])
            for o in p['opts']: o['pc'] = round(100 * o['n'] / p['total']) if p['total'] else 0
        elif p['done'] or p['status'] != 'Open':
            p['answers'] = db.q('SELECT answer_text, voter FROM poll_votes WHERE poll_id=? ORDER BY id DESC LIMIT 100', [p['id']]) if is_admin else []
    return render('polls.html', 'Polls and surveys', 'polls.php', lst=lst, me=me, is_admin=is_admin)


@page('quizzes.php')
def quizzes():
    me = user()['username']; is_admin = user()['role'] == 'admin'
    qid_g = int(request.args.get('id') or 0) if request.args.get('id', '').isdigit() else 0
    take = int(request.args.get('take') or 0) if request.args.get('take', '').isdigit() else 0
    if request.method == 'POST':
        f = request.form; act = f.get('action', ''); qid = int(f.get('quiz') or 0); now = now_s()
        back = '/quizzes?id=%d' % qid if qid else '/quizzes'
        try:
            if act == 'create':
                t = (f.get('title') or '').strip()
                if not t: raise ValueError('Enter a quiz title.')
                try: pp = min(100, max(0, int(f.get('pass_pct') or 50)))
                except ValueError: pp = 50
                nid = db.ex('INSERT INTO quizzes(title,subject,grade,pass_pct,created_by,created_at) VALUES(?,?,?,?,?,?)', [t[:150], (f.get('subject') or '').strip()[:60], (f.get('grade') or '').strip()[:30], pp, me, now])
                return redirect('/quizzes?id=%d' % nid)
            elif act == 'question':
                q = (f.get('question') or '').strip(); o = {k: (f.get('opt_' + k) or '').strip()[:200] for k in 'abcd'}; c = (f.get('correct') or 'A').upper()
                if not q or not o['a'] or not o['b']: raise ValueError('Enter the question and at least options A and B.')
                if c not in 'ABCD' or len(c) != 1 or not o[c.lower()]: raise ValueError('The correct answer must be one of the filled options.')
                db.ex('INSERT INTO quiz_questions(quiz_id,question,opt_a,opt_b,opt_c,opt_d,correct) VALUES(?,?,?,?,?,?,?)', [qid, q[:500], o['a'], o['b'], o['c'], o['d'], c]); flash('Question added.')
            elif act == 'delq':
                db.ex('DELETE FROM quiz_questions WHERE id=? AND quiz_id=?', [int(f.get('qid') or 0), qid]); flash('Question removed.')
            elif act == 'publish':
                if not db.val('SELECT COUNT(*) FROM quiz_questions WHERE quiz_id=?', [qid]): raise ValueError('Add at least one question first.')
                db.ex("UPDATE quizzes SET status=IF(status='Draft','Published','Draft') WHERE id=?", [qid]); flash('Updated.')
            elif act == 'delete' and is_admin:
                db.ex('DELETE FROM quizzes WHERE id=?', [qid]); flash('Quiz removed.'); return redirect('/quizzes')
            elif act == 'submit':
                z = db.q1("SELECT * FROM quizzes WHERE id=? AND status='Published'", [qid])
                if not z: raise ValueError('This quiz is not available.')
                sid = db.val('SELECT id FROM students WHERE code=? AND active=1', [(f.get('code') or '').strip().upper()])
                if not sid: raise ValueError('Unknown or inactive student ID.')
                qs = db.q('SELECT id, correct FROM quiz_questions WHERE quiz_id=?', [qid])
                score = sum(1 for r in qs if (f.get('a[%d]' % r['id']) or '').upper() == r['correct'])
                db.ex('INSERT INTO quiz_attempts(quiz_id,student_id,score,total,taken_at,taken_by) VALUES(?,?,?,?,?,?)', [qid, sid, score, len(qs), now, me])
                pct = round(100 * score / len(qs)) if qs else 0
                flash('Score: %d / %d (%d%%) – %s' % (score, len(qs), pct, 'passed.' if pct >= z['pass_pct'] else 'below the pass mark.'))
        except db.DBError: flash('Database error. Nothing was saved.', True)
        except ValueError as x: flash(str(x), True)
        return redirect(back)
    z = None
    if qid_g or take:
        z = db.q1('SELECT * FROM quizzes WHERE id=?', [qid_g or take])
        if not z: flash('Quiz not found.', True); return redirect('/quizzes')
    if z:
        qs = db.q('SELECT * FROM quiz_questions WHERE quiz_id=? ORDER BY id', [z['id']])
        if take:
            return render('quiz_take.html', z['title'], 'quizzes.php', z=z, qs=qs)
        at = db.q('SELECT a.*, s.full_name, s.code, s.grade FROM quiz_attempts a JOIN students s ON s.id=a.student_id WHERE a.quiz_id=? ORDER BY a.id DESC LIMIT 200', [z['id']])
        for a in at: a['pc'] = round(100 * a['score'] / a['total']) if a['total'] else 0
        return render('quiz_view.html', z['title'], 'quizzes.php', z=z, qs=qs, at=at)
    rows = db.q('SELECT z.*, (SELECT COUNT(*) FROM quiz_questions q WHERE q.quiz_id=z.id) nq, (SELECT COUNT(*) FROM quiz_attempts a WHERE a.quiz_id=z.id) na FROM quizzes z ORDER BY id DESC LIMIT 200')
    return render('quizzes.html', 'Quizzes and assessment', 'quizzes.php', rows=rows, grades=_grades(), is_admin=is_admin)


@page('esign.php')
def esign():
    me = user()['username']; is_admin = user()['role'] == 'admin'
    host = request.host if re.fullmatch(r'[A-Za-z0-9.-]+(:\d+)?', request.host or '') else 'localhost'
    base = ('https://' if is_https() else 'http://') + host + '/sign?t='
    if request.method == 'POST':
        f = request.form; act = f.get('action', '')
        try:
            if act == 'create':
                t = (f.get('title') or '').strip(); b = (f.get('body') or '').strip(); n = (f.get('signer_name') or '').strip()
                if not t or not b or not n: raise ValueError('Enter the title, the text to sign and the signer name.')
                b = b[:20000]
                db.ex('INSERT INTO esign_requests(title,body,signer_name,signer_contact,token,body_hash,created_by,created_at) VALUES(?,?,?,?,?,?,?,?)',
                      [t[:150], b, n[:120], (f.get('signer_contact') or '').strip()[:80], secrets.token_hex(20), hashlib.sha256(b.encode()).hexdigest(), me, now_s()])
                flash('Request created. Copy the signing link and send it to the signer.')
            elif act == 'cancel': db.ex("UPDATE esign_requests SET status='Cancelled' WHERE id=? AND status='Pending'", [int(f.get('id') or 0)]); flash('Cancelled.')
            elif act == 'delete' and is_admin: db.ex('DELETE FROM esign_requests WHERE id=?', [int(f.get('id') or 0)]); flash('Removed.')
        except db.DBError: flash('Database error. Nothing was saved.', True)
        except ValueError as x: flash(str(x), True)
        return redirect('/esign')
    view = None
    if request.args.get('view', '').isdigit():
        view = db.q1('SELECT * FROM esign_requests WHERE id=?', [int(request.args['view'])])
        if view:
            view['sig_ok'] = bool(re.fullmatch(r'data:image/png;base64,[A-Za-z0-9+/=]+', view['signature'] or ''))
            view['hash_ok'] = hashlib.sha256(view['body'].encode()).hexdigest() == view['body_hash']
    rows = db.q('SELECT id,title,signer_name,signer_contact,token,status,signed_name,signed_at,created_by,created_at FROM esign_requests ORDER BY id DESC LIMIT 200')
    return render('esign.html', 'E-signature', 'esign.php', rows=rows, view=view, base=base, is_admin=is_admin)


@page('campaigns.php')
def campaigns():
    def recipients(gr):
        return [r for r in db.q("SELECT g.email, MIN(g.name) name FROM guardians g JOIN students s ON s.id=g.student_id WHERE s.active=1 AND g.email<>'' AND (?='' OR s.grade=?) GROUP BY g.email", [gr, gr]) if valid_email(r['email'])]
    if request.method == 'POST':
        f = request.form
        try:
            sub = (f.get('subject') or '').strip(); body = (f.get('body') or '').strip(); gr = (f.get('grade') or '').strip()
            if not sub or not body: raise ValueError('Enter a subject and a message.')
            if not f.get('confirm'): raise ValueError('Tick the box to confirm sending.')
            lst = recipients(gr)
            if not lst: raise ValueError('No guardian email addresses found for that audience.')
            if len(lst) > 500: raise ValueError('More than 500 recipients. Choose one class at a time.')
            sent = fail = 0; first = ''
            for r in lst:
                try:
                    send_email(r['email'], body[:5000].replace('{guardian}', r['name'] or 'Parent'), sub[:150]); sent += 1
                except Exception as x:
                    fail += 1; first = first or str(x)
            db.ex('INSERT INTO campaigns(subject,body,grade,sent_count,failed_count,created_by,created_at) VALUES(?,?,?,?,?,?,?)', [sub[:150], body[:5000], gr, sent, fail, user()['username'], now_s()])
            flash('Sent to %d address(es).' % sent + (' %d failed: %s' % (fail, first) if fail else ''), sent == 0)
        except db.DBError: flash('Database error.', True)
        except ValueError as x: flash(str(x), True)
        return redirect('/campaigns')
    grades = _grades()
    return render('campaigns.html', 'Email marketing and campaigns', 'campaigns.php', rows=db.q('SELECT * FROM campaigns ORDER BY id DESC LIMIT 100'),
                  all_count=len(recipients('')), grades=[(g, len(recipients(g))) for g in grades])


@page('whatsapp.php')
def whatsapp():
    # v20: one-click real send through the WhatsApp Business Cloud API when configured
    if request.method == 'POST':
        f = request.form
        from ..integrations import wa_send, _wa_params
        tok, pid = _wa_params()
        if not (tok and pid):
            flash('WhatsApp Cloud API is not configured. Set it up on the Integrations page.', True)
        else:
            num = re.sub(r'\D', '', normalize_phone(f.get('phone') or ''))
            if len(num) < 9:
                flash('That phone number is not valid.', True)
            else:
                ok, detail = wa_send(num, (f.get('text') or '').strip()[:4096])
                flash(('WhatsApp: ' if ok else 'WhatsApp failed: ') + detail, not ok)
        return redirect('/whatsapp')
    gr = (request.args.get('grade') or '').strip(); q = (request.args.get('q') or '').strip()
    msg = (request.args.get('msg') or '').strip() or 'Hello {guardian}, this is %s about {student}: ' % cfg('school_name')
    like = '%' + q.replace('\\', '\\\\').replace('%', '\\%').replace('_', '\\_') + '%'
    rows = db.q("SELECT s.full_name, s.code, s.grade, g.name, g.phone FROM students s JOIN guardians g ON g.student_id=s.id WHERE s.active=1 AND g.phone<>'' AND (?='' OR s.grade=?) AND (?='' OR s.full_name LIKE ? OR s.code LIKE ?) ORDER BY s.grade, s.full_name LIMIT 300", [gr, gr, q, like, like])
    for r in rows:
        n = re.sub(r'\D', '', normalize_phone(r['phone']))
        r['link'] = 'https://wa.me/%s?text=%s' % (n, quote(msg.replace('{guardian}', r['name'] or 'Parent').replace('{student}', r['full_name']), safe='')) if len(n) >= 9 else ''
    from ..integrations import _wa_params
    wa_on = all(_wa_params())
    return render('whatsapp.html', 'WhatsApp message links', 'whatsapp.php', rows=rows, grades=_grades(), gr=gr, q=q, msg=msg, wa_on=wa_on)
