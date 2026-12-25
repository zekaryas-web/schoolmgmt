"""v21 (Phase 4, 8, 9): question bank, early-warning page, analytics with charts, iCal feed."""
import csv, io
from datetime import datetime, timedelta

from flask import request, redirect, Response, session

from ..web import app, page, render, user, flash, money, audit, can_open
from .. import db
from ..phpcompat import now_s, today, valid_date
from ..cfg import cfg
from .. import insights as INS
from .. import academic_core as AC
from .. import ai as AI


def _stats(*cells):
    from markupsafe import Markup, escape
    return Markup('<div class="stats">' + ''.join(
        '<div><b%s>%s</b><span>%s</span></div>' % (' class="bad"' if bad else '', escape(v), lab)
        for v, lab, bad in cells) + '</div>')


def bar_chart(data, width=560, height=140, color='#3b82c4'):
    """A dependency-free SVG bar chart: data = [(label, value), ...]."""
    if not data:
        return '<p class="muted">No data yet.</p>'
    mx = max((v for _, v in data), default=1) or 1
    n = len(data); bw = width / n
    parts = ['<svg viewBox="0 0 %d %d" style="width:100%%;max-width:%dpx;height:auto" role="img">' % (width, height + 22, width)]
    for i, (lab, v) in enumerate(data):
        h = max(2, (v / mx) * (height - 10))
        x = i * bw + bw * 0.12
        parts.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s" rx="2"><title>%s: %s</title></rect>'
                     % (x, height - h, bw * 0.76, h, color, lab, v))
        parts.append('<text x="%.1f" y="%d" font-size="9" text-anchor="middle" fill="#888">%s</text>' % (x + bw * 0.38, height + 12, lab[:7]))
        parts.append('<text x="%.1f" y="%.1f" font-size="9" text-anchor="middle" fill="#555">%s</text>' % (x + bw * 0.38, height - h - 3, v))
    parts.append('</svg>')
    return ''.join(parts)


# ---------------- Question bank (Phase 4) ----------------

KINDS = ('mcq', 'truefalse', 'essay', 'matching')
DIFFS = ('easy', 'medium', 'hard')


@page('questionbank.php')
def questionbank():
    grades = db.col("SELECT DISTINCT grade FROM students WHERE active=1 AND grade<>'' ORDER BY grade")
    if request.method == 'POST':
        f = request.form; act = f.get('action', '')
        try:
            if act == 'save':
                q = (f.get('question') or '').strip()[:500]
                if not q: raise ValueError('Enter the question text.')
                kind = f.get('kind') if f.get('kind') in KINDS else 'mcq'
                correct = (f.get('correct') or 'A').upper()
                if kind in ('mcq', 'truefalse') and correct not in ('A', 'B', 'C', 'D'): raise ValueError('The answer must be A, B, C or D.')
                if kind in ('mcq', 'truefalse') and not any((f.get(o) or '').strip() for o in ('opt_a', 'opt_b', 'opt_c', 'opt_d')):
                    raise ValueError('Give at least one option.')
                diff = f.get('difficulty') if f.get('difficulty') in DIFFS else AC.estimate_difficulty(q, [f.get(o) for o in ('opt_a', 'opt_b', 'opt_c', 'opt_d')])
                # duplicate detection: refuse exact duplicates, warn on near-duplicates
                same = db.q('SELECT id, question FROM question_bank WHERE grade=? AND subject=?',
                            [(f.get('grade') or '').strip()[:30], (f.get('subject') or '').strip()[:60]])
                dup = AC.find_duplicate(q, same, threshold=0.95)
                if dup: raise ValueError('That exact question already exists (question #%d).' % dup['id'])
                near = AC.find_duplicate(q, same, threshold=0.85)
                status = 'Approved' if f.get('approve') or not AI.provider_ready() else 'Pending'
                db.ex('INSERT INTO question_bank(grade,subject,question,opt_a,opt_b,opt_c,opt_d,correct,points,kind,difficulty,status,source,created_by,created_at) '
                      'VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)',
                      [(f.get('grade') or '').strip()[:30], (f.get('subject') or '').strip()[:60], q,
                       (f.get('opt_a') or '').strip()[:200], (f.get('opt_b') or '').strip()[:200],
                       (f.get('opt_c') or '').strip()[:200], (f.get('opt_d') or '').strip()[:200],
                       correct, max(1, min(20, int(f.get('points') or 1) if (f.get('points') or '').isdigit() else 1)),
                       kind, diff, status, 'teacher', user()['username'], now_s()])
                flash('Question saved to the bank.' + (' A similar question already exists (#%d) — review it.' % near['id'] if near else '')
                      + (' Awaiting approval before it can be used in quizzes.' if status == 'Pending' else ''))
            elif act == 'ai_draft':
                if not can_open('questionbank.php'):
                    raise ValueError('Not allowed.')
                material = (f.get('material') or '').strip()
                qs, err = AC.generate_questions(material, subject=(f.get('subject') or '').strip(),
                                                grade=(f.get('grade') or '').strip(),
                                                difficulty=(f.get('difficulty') or 'medium'),
                                                count=f.get('count') or 5, username=user()['username'])
                if err: raise ValueError(err)
                n = 0
                for it in qs:
                    db.ex('INSERT INTO question_bank(grade,subject,question,opt_a,opt_b,opt_c,opt_d,correct,points,kind,difficulty,status,source,created_by,created_at) '
                          'VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)',
                          [(f.get('grade') or '').strip()[:30], (f.get('subject') or '').strip()[:60], it['question'],
                           it['opt_a'], it['opt_b'], it['opt_c'], it['opt_d'], it['correct'], 1, 'mcq', it['difficulty'],
                           'Pending', 'AI draft', user()['username'], now_s()])
                    n += 1
                audit('AI drafted %d question(s)' % n)
                flash('%d draft question(s) saved as Pending. A teacher must approve them before they can be used in a quiz. Nothing was published automatically.' % n)
            elif act == 'approve':
                ids = [int(k[3:-1]) for k in f if k.startswith('id[') and k.endswith(']') and k[3:-1].isdigit()]
                n = 0
                for i in ids:
                    n += db.exn("UPDATE question_bank SET status='Approved', source=CONCAT(source,'+teacher-approved') WHERE id=? AND status='Pending'", [i])
                flash('%d question(s) approved.' % n if n else 'Nothing pending was ticked.')
            elif act == 'delete':
                db.ex('DELETE FROM question_bank WHERE id=?', [int(f.get('id') or 0)])
                flash('Question removed.')
            elif act == 'export':
                pass
            elif act == 'import_quiz':
                qid = int(f.get('quiz') or 0)
                quiz = db.q1('SELECT id FROM quizzes WHERE id=?', [qid])
                if not quiz: raise ValueError('Choose a quiz to fill.')
                ids = [int(k[4:-1]) for k in f if k.startswith('use[') and k.endswith(']') and k[4:-1].isdigit()]
                rows = 0
                for qid_ in ids:
                    b = db.q1("SELECT * FROM question_bank WHERE id=? AND status='Approved'", [qid_])
                    if not b: continue
                    db.ex('INSERT INTO quiz_questions(quiz_id,question,opt_a,opt_b,opt_c,opt_d,correct) VALUES(?,?,?,?,?,?,?)',
                          [quiz['id'], b['question'], b['opt_a'], b['opt_b'], b['opt_c'], b['opt_d'], b['correct']])
                    rows += 1
                flash('%d question(s) copied into the quiz.' % rows if rows else 'No ticked questions found.')
            audit('question bank: ' + act)
        except ValueError as x:
            flash(str(x), True)
        except db.DBError:
            app.logger.exception('question bank failed')
            flash('Database error. Nothing was saved.', True)
        return redirect('/questionbank')
    if 'export' in request.args:
        buf = io.StringIO(); w = csv.writer(buf)
        w.writerow(['grade', 'subject', 'question', 'opt_a', 'opt_b', 'opt_c', 'opt_d', 'correct', 'points'])
        for r in db.q('SELECT grade,subject,question,opt_a,opt_b,opt_c,opt_d,correct,points FROM question_bank ORDER BY grade, subject, id'):
            w.writerow([r[c] if r[c] is not None else '' for c in ('grade', 'subject', 'question', 'opt_a', 'opt_b', 'opt_c', 'opt_d', 'correct', 'points')])
        resp = Response('\ufeff' + buf.getvalue(), mimetype='text/csv; charset=utf-8')
        resp.headers['Content-Disposition'] = 'attachment; filename="question-bank-%s.csv"' % today()
        return resp
    gr = (request.args.get('grade') or '').strip(); su = (request.args.get('subject') or '').strip()
    where, p = '', []
    if gr: where += ' AND grade=?'; p.append(gr)
    if su: where += ' AND subject LIKE ?'; p.append('%' + su + '%')
    rows = db.q('SELECT * FROM question_bank WHERE 1=1%s ORDER BY id DESC LIMIT 300' % where, p)
    pending = db.q("SELECT id, question, subject, difficulty FROM question_bank WHERE status='Pending' ORDER BY id DESC LIMIT 100")
    subjects = db.col('SELECT DISTINCT subject FROM question_bank WHERE subject<>\'\' ORDER BY subject')
    quizzes = db.q("SELECT id, title, status FROM quizzes ORDER BY id DESC LIMIT 30")
    return render('questionbank.html', 'Question bank', 'questionbank.php', grades=grades, subjects=subjects,
                  rows=rows, gr=gr, su=su, quizzes=quizzes, pending=pending, kinds=KINDS, diffs=DIFFS,
                  ready=AI.provider_ready())


# ---------------- Early warning (Phase 8) ----------------

@page('insights.php')
def insights():
    rows = INS.survey()
    n_risk = sum(1 for r in rows if r['level'] == 'at risk')
    n_watch = sum(1 for r in rows if r['level'] == 'watch')
    top = _stats((n_risk, 'students at risk', n_risk > 0), (n_watch, 'on watch', n_watch > 0),
                 (len(rows) - n_risk - n_watch, 'no signals', False))
    if 'export' in request.args and rows:
        buf = io.StringIO(); w = csv.writer(buf)
        w.writerow(['code', 'full_name', 'grade', 'risk', 'level', 'attendance %', 'avg mark %', 'reasons'])
        for r in rows:
            w.writerow([r['code'], r['full_name'], r['grade'], r['risk'], r['level'], r['attendance'], r['avg'], r['reasons']])
        resp = Response('\ufeff' + buf.getvalue(), mimetype='text/csv; charset=utf-8')
        resp.headers['Content-Disposition'] = 'attachment; filename="early-warning-%s.csv"' % today()
        return resp
    return render('insights.html', 'Early warning', 'insights.php', rows=rows, top=top)


# ---------------- Analytics (Phase 9) ----------------

@page('analytics.php')
def analytics():
    def rows_or_none(sql, p=()):
        try: return db.q(sql, p)
        except db.DBError: return []
    scans = rows_or_none("SELECT DATE(scanned_at) d, COUNT(*) n FROM attendance WHERE scanned_at>=DATE_SUB(CURDATE(), INTERVAL 14 DAY) GROUP BY d ORDER BY d")
    fees = rows_or_none("SELECT DATE_FORMAT(paid_at,'%Y-%m') m, SUM(amount) n FROM fee_payments WHERE paid_at>=DATE_SUB(CURDATE(), INTERVAL 6 MONTH) GROUP BY m ORDER BY m")
    top_students = rows_or_none(
        "SELECT s.code, s.full_name, s.grade, AVG(m.score / GREATEST(x.max_score,1) * 100) avg FROM marks m "
        "JOIN exams x ON x.id=m.exam_id JOIN students s ON s.id=m.student_id WHERE s.active=1 "
        "GROUP BY s.id, s.code, s.full_name, s.grade HAVING avg IS NOT NULL ORDER BY avg DESC LIMIT 10")
    by_grade = rows_or_none(
        "SELECT s.grade, AVG(m.score / GREATEST(x.max_score,1) * 100) avg FROM marks m "
        "JOIN exams x ON x.id=m.exam_id JOIN students s ON s.id=m.student_id WHERE s.active=1 AND s.grade<>'' "
        "GROUP BY s.grade ORDER BY s.grade")
    charts = {
        'scans': bar_chart([(str(r['d'])[5:], int(r['n'])) for r in scans]),
        'fees': bar_chart([(r['m'], float(r['n'])) for r in fees], color='#2e8b57'),
        'grades': bar_chart([(r['grade'], round(float(r['avg'] or 0))) for r in by_grade], color='#b4632e'),
    }
    gpa_note = ''
    if top_students:
        for r in top_students:
            r['gpa'] = AC.gpa([float(r['avg'])])
        gpa_note = 'GPA from the institution grading scale (Settings → grading): ' + ', '.join(
            '%s%%+=%s (%s)' % (int(row['min']), row['letter'], row['points']) for row in AC.grading_scale() if row['min'] > 0) + '.'
    try:
        n_active = int(db.val('SELECT COUNT(*) FROM students WHERE active=1') or 0)
    except db.DBError:
        n_active = 0
    return render('analytics.html', 'Analytics', 'analytics.php', charts=charts, top_students=top_students, gpa_note=gpa_note,
                  top=_stats((n_active, 'active students', False),
                             (sum(int(r['n']) for r in scans), 'scans in 14 days', False)))


# ---------------- iCal feed (Phase 7) ----------------

def _ics_escape(s):
    return str(s).replace('\\', '\\\\').replace(';', '\\;').replace(',', '\\,').replace('\n', '\\n')


@page('calendar.ics.php', rule='/calendar.ics', endpoint='calendar_ics', login=False)
def calendar_ics():
    # Calendar apps cannot sign in, so they use the device key; browsers use the normal session.
    from ..cfg import device_key_ok
    from flask import abort
    allowed = bool(user() or session.get('student')) or (device_key_ok() and request.args.get('key') == cfg('device_key'))
    if not allowed:
        r401 = Response('Calendar feed: sign in, or add ?key=<device key> (Settings page).', 401)
        r401.headers['WWW-Authenticate'] = 'Bearer'
        return r401
    """Real RFC 5545 feed of school events — subscribe from Google Calendar, Outlook or a phone."""
    lines = ['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//School Gate//EN', 'CALSCALE:GREGORIAN']
    try:
        events = db.q('SELECT * FROM events ORDER BY event_date DESC LIMIT 500')
    except db.DBError:
        events = []
    stamp = datetime.now().strftime('%Y%m%dT%H%M%SZ')
    for i, e in enumerate(events):
        d = str(e.get('event_date') or '')
        if not d: continue
        t = str(e.get('event_time') or '08:00')[:5]
        try:
            dt = datetime.strptime(d + ' ' + t, '%Y-%m-%d %H:%M') + timedelta(hours=2)   # local Africa/Nairobi convention
        except ValueError:
            continue
        lines += ['BEGIN:VEVENT', 'UID:school-gate-%d-%s@school' % (e['id'], d),
                  'DTSTAMP:' + stamp,
                  'DTSTART:%s' % dt.strftime('%Y%m%dT%H%M%SZ'),
                  'SUMMARY:' + _ics_escape(e.get('title', '')),
                  'DESCRIPTION:' + _ics_escape((e.get('details') or '')[:300]),
                  'END:VEVENT']
    lines.append('END:VCALENDAR')
    r = Response('\r\n'.join(lines), mimetype='text/calendar; charset=utf-8')
    r.headers['Content-Disposition'] = 'inline; filename="school-calendar.ics"'
    return r
