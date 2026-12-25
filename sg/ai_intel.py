"""Phase 11: AI intelligence engine — deterministic, database-computed
analysis for academics, finance, documents and administrative automation.

Every function takes `db` as its first parameter so it is unit-testable with
a stub and produces the same numbers the dashboard pages show. Nothing here
is generated text from an external service: all statements are computed from
real tables and are advisory only — a human makes the final decision.

Permission model mirrors the rest of the AI engine: the caller passes the
set of page keys the signed-in user may open (web.can_open); a section whose
page is not in that set produces nothing at all (structural isolation).
"""
import re

from .phpcompat import today


def _safe(fn, default=None):
    try:
        return fn()
    except Exception:
        return default() if callable(default) else default


def _money(v):
    try:
        return '{:,.2f}'.format(float(v or 0))
    except (TypeError, ValueError):
        return '0.00'


def _pct(v):
    try:
        return '%.1f%%' % (float(v or 0))
    except (TypeError, ValueError):
        return '0.0%'


# ====================================================================
# 1. ACADEMIC INTELLIGENCE
# ====================================================================

def subject_comparison(db):
    """Average score percentage per subject across all recorded marks."""
    rows = _safe(lambda: db.q(
        "SELECT m.subject, AVG(m.score / GREATEST(x.max_score,1) * 100) a, COUNT(*) n "
        "FROM marks m JOIN exams x ON x.id = m.exam_id GROUP BY m.subject HAVING n > 0 "
        "ORDER BY a DESC"), [])
    return [{'subject': r['subject'], 'avg': float(r['a'] or 0), 'marks': int(r['n'])} for r in rows]


def class_performance(db):
    """Average per grade (class) so weak classes stand out."""
    rows = _safe(lambda: db.q(
        "SELECT s.grade, AVG(m.score / GREATEST(x.max_score,1) * 100) a, COUNT(DISTINCT s.id) n "
        "FROM marks m JOIN exams x ON x.id = m.exam_id JOIN students s ON s.id = m.student_id "
        "WHERE s.active=1 GROUP BY s.grade HAVING n > 0 ORDER BY a DESC"), [])
    return [{'grade': r['grade'], 'avg': float(r['a'] or 0), 'students': int(r['n'])} for r in rows]


def academic_trend(db, months=6):
    """Average percentage per month over recent exam activity."""
    rows = _safe(lambda: db.q(
        "SELECT DATE_FORMAT(x.exam_date, '%%Y-%%m') ym, AVG(m.score / GREATEST(x.max_score,1) * 100) a "
        "FROM marks m JOIN exams x ON x.id = m.exam_id GROUP BY ym ORDER BY ym DESC LIMIT %d" % int(months)), [])
    return [{'ym': r['ym'], 'avg': float(r['a'] or 0)} for r in rows][::-1]


def students_needing_support(db, limit=10):
    """Early-warning list (reuse sg.insights survey; never invented)."""
    try:
        from .insights import survey
        rows = survey()
    except Exception:
        return []
    return [r for r in rows if r['level'] in ('at risk', 'watch')][:limit]


def _recommendations(avg, attendance_pct, balance):
    """Rule-based personalised learning recommendations (advisory only)."""
    tips = []
    if avg is None:
        tips.append('No marks recorded yet — sit the next assessment to establish a baseline.')
    else:
        if avg >= 75:
            tips.append('Strong average (%s): consider extension tasks or leading a study group.' % _pct(avg))
        elif avg >= 50:
            tips.append('Average of %s: focus revision on the weakest subjects shown above.' % _pct(avg))
        else:
            tips.append('Average of %s is below 50%%: request remedial support from the class teacher.' % _pct(avg))
    if attendance_pct is not None and attendance_pct < 85:
        tips.append('Attendance of %s is low — frequent absence is the fastest way to fall behind.' % _pct(attendance_pct))
    if balance and balance > 0:
        tips.append('Outstanding fee balance of %s — see the accounts office to stay in good standing.' % _money(balance))
    if not tips:
        tips.append('Performance, attendance and fees are all in good shape. Keep it up.')
    return tips


def student_report(db, sid):
    """One student's own academic picture: marks, attendance, fees, tips."""
    s = _safe(lambda: db.q1('SELECT id, code, full_name, grade FROM students WHERE id=?', [sid]))
    if not s:
        return None
    marks = _safe(lambda: db.q(
        "SELECT m.subject, x.name AS title, m.score, x.max_score, x.exam_date FROM marks m "
        "JOIN exams x ON x.id = m.exam_id WHERE m.student_id=? ORDER BY x.exam_date DESC LIMIT 20", [sid]), [])
    avg = None
    if marks:
        try:
            avg = sum(float(m['score']) / max(float(m['max_score'] or 1), 1) * 100 for m in marks) / len(marks)
        except (TypeError, ZeroDivisionError, ValueError):
            avg = None
    active = 1
    arrived = _safe(lambda: int(db.val(
        "SELECT COUNT(*) FROM attendance a JOIN students s ON s.id=a.student_id "
        "WHERE a.student_id=? AND a.event_type='in' AND a.scanned_at>=DATE_SUB(CURDATE(), INTERVAL 30 DAY)", [sid]) or 0), 0)
    # attendance percentage over last 30 school days is approximated by arrivals / days-in-range
    att_pct = min(100.0, arrived / 30.0 * 100) if arrived else None
    billed = _safe(lambda: float(db.val('SELECT COALESCE(SUM(amount),0) FROM fee_invoices WHERE student_id=?', [sid]) or 0), 0.0)
    paid = _safe(lambda: float(db.val('SELECT COALESCE(SUM(amount),0) FROM fee_payments WHERE student_id=?', [sid]) or 0), 0.0)
    return {
        'student': s, 'marks': marks, 'avg': avg, 'attendance_pct': att_pct,
        'balance': billed - paid,
        'tips': _recommendations(avg, att_pct, billed - paid),
    }


def teacher_insights(db, user_id):
    """Averages for the classes a teacher owns (teacher_classes)."""
    rows = _safe(lambda: db.q(
        "SELECT tc.grade, tc.subject, AVG(m.score / GREATEST(x.max_score,1) * 100) a, COUNT(DISTINCT s.id) n "
        "FROM teacher_classes tc LEFT JOIN exams x ON x.grade = tc.grade "
        "LEFT JOIN marks m ON m.exam_id = x.id AND m.subject = tc.subject LEFT JOIN students s ON s.id = m.student_id AND s.active=1 "
        "WHERE tc.user_id=? GROUP BY tc.grade, tc.subject", [user_id]), [])
    return [{'grade': r['grade'], 'subject': r['subject'],
             'avg': float(r['a']) if r['a'] is not None else None, 'students': int(r['n'] or 0)} for r in rows]


def academic_intel(db, allowed, role='', user_id=0):
    """Bundle for the AI Intelligence page. Sections only if permitted."""
    out = {}
    if role in ('admin', 'teacher'):
        out['subjects'] = subject_comparison(db)
        out['classes'] = class_performance(db)
        out['trend'] = academic_trend(db)
        out['support'] = students_needing_support(db)
    if role == 'teacher':
        out['mine'] = teacher_insights(db, user_id)
    return out


# ====================================================================
# 2. FINANCIAL INTELLIGENCE
# ====================================================================

def monthly_collections(db, months=6):
    rows = _safe(lambda: db.q(
        "SELECT DATE_FORMAT(paid_at, '%%Y-%%m') ym, SUM(amount) t FROM fee_payments "
        "GROUP BY ym ORDER BY ym DESC LIMIT %d" % int(months)), [])
    return [{'ym': r['ym'], 'total': float(r['t'] or 0)} for r in rows][::-1]


def predict_collection(db):
    """Simple least-squares trend on recent monthly collections.
    Returns (next_month_prediction, direction) or None with too little data.
    Statistical extrapolation — clearly advisory."""
    hist = monthly_collections(db, 6)
    pts = [h['total'] for h in hist]
    n = len(pts)
    if n < 3:
        return None
    xs = list(range(n))
    mx = sum(xs) / n
    my = sum(pts) / n
    denom = sum((x - mx) ** 2 for x in xs)
    if denom == 0:
        return None
    slope = sum((xs[i] - mx) * (pts[i] - my) for i in range(n)) / denom
    nxt = max(0.0, my + slope * (n - mx))
    return {'prediction': nxt, 'direction': 'rising' if slope > 0 else ('falling' if slope < 0 else 'flat'),
            'based_on': n}


def expense_breakdown(db, months=6):
    rows = _safe(lambda: db.q(
        "SELECT category, SUM(amount) t, COUNT(*) n FROM expenses "
        "WHERE spent_on>=DATE_SUB(CURDATE(), INTERVAL %d MONTH) GROUP BY category ORDER BY t DESC" % int(months)), [])
    return [{'category': r['category'] or 'Uncategorised', 'total': float(r['t'] or 0), 'count': int(r['n'])} for r in rows]


def budget_status(db):
    rows = _safe(lambda: db.q(
        "SELECT b.category AS name, b.amount budget, COALESCE((SELECT SUM(e.amount) FROM expenses e "
        "WHERE e.category=b.category AND SUBSTR(e.spent_on,1,7)=b.period),0) spent "
        "FROM budgets b ORDER BY b.period DESC, b.category"), [])
    out = []
    for r in rows:
        b = float(r['budget'] or 0); sp = float(r['spent'] or 0)
        out.append({'name': r['name'], 'budget': b, 'spent': sp,
                    'remaining': b - sp, 'over': sp > b and b > 0})
    return out


def unusual_transactions(db, sigma=2.0, limit=8):
    """Payments further than `sigma` standard deviations from the mean —
    statistical outliers flagged for a human to review, never accusations."""
    st = _safe(lambda: db.q1(
        'SELECT AVG(amount) a, STDDEV_POP(amount) s, COUNT(*) n FROM fee_payments'), None)
    if not st or st['a'] is None or not st['s'] or int(st['n']) < 5:
        return [], 'Not enough payment history for statistics (need at least 5 payments).'
    mean, sd = float(st['a']), float(st['s'])
    rows = _safe(lambda: db.q(
        "SELECT p.id, p.amount, p.method, p.paid_at, s.full_name FROM fee_payments p "
        "JOIN students s ON s.id=p.student_id WHERE p.amount > %s OR p.amount < GREATEST(%s, 0) "
        "ORDER BY p.id DESC LIMIT %d" % (mean + sigma * sd, mean - sigma * sd, int(limit))), [])
    return rows, 'Mean %s, std-dev %s — flagged beyond 2 sigma. Review before acting.' % (_money(mean), _money(sd))


def outstanding_aging(db):
    rows = _safe(lambda: db.q(
        "SELECT CASE WHEN due_date IS NULL OR due_date>=CURDATE() THEN 'not yet due' "
        "WHEN due_date>=DATE_SUB(CURDATE(), INTERVAL 30 DAY) THEN '1-30 days overdue' "
        "WHEN due_date>=DATE_SUB(CURDATE(), INTERVAL 90 DAY) THEN '31-90 days overdue' "
        "ELSE '90+ days overdue' END bucket, SUM(amount) t, COUNT(*) n "
        "FROM fee_invoices i WHERE (i.amount - COALESCE((SELECT SUM(p.amount) FROM fee_payments p "
        "WHERE p.student_id=i.student_id),0)) > 0 GROUP BY bucket"), [])
    return [{'bucket': r['bucket'], 'total': float(r['t'] or 0), 'count': int(r['n'])} for r in rows]


def financial_intel(db, allowed):
    out = {}
    if 'fees.php' not in allowed:
        return out
    out['collections'] = monthly_collections(db)
    out['prediction'] = predict_collection(db)
    out['expenses'] = expense_breakdown(db)
    out['budgets'] = budget_status(db)
    flagged, note = unusual_transactions(db)
    out['unusual'] = flagged
    out['unusual_note'] = note
    out['aging'] = outstanding_aging(db)
    billed = _safe(lambda: float(db.val('SELECT COALESCE(SUM(amount),0) FROM fee_invoices') or 0), 0.0)
    paid = _safe(lambda: float(db.val('SELECT COALESCE(SUM(amount),0) FROM fee_payments') or 0), 0.0)
    out['collection_rate'] = (paid / billed * 100) if billed else None
    return out


# ====================================================================
# 3. DOCUMENT INTELLIGENCE
# ====================================================================

_CLASSIFY_RULES = [
    ('policy', r'policy|regulation|bylaw|guideline|code of conduct|handbook'),
    ('finance', r'invoice|receipt|budget|fee|payment|treasury|audit'),
    ('academic', r'syllabus|curriculum|exam|timetable|report card|scheme of work'),
    ('HR', r'appointment|contract|leave|payroll|staff|appraisal'),
    ('minute', r'minutes|agenda|meeting|resolution'),
]


def classify_text(text):
    t = (text or '')[:6000].lower()
    for label, pat in _CLASSIFY_RULES:
        if re.search(pat, t):
            return label
    return 'general'


def doc_search(db, query, limit=12):
    """Full search over document titles and extracted text (doc_text cache).
    The caller is responsible for permissions (documents.php) and for
    filtering admin_only rows for non-admins."""
    q = (query or '').strip()
    if not q:
        return []
    like = '%' + q + '%'
    rows = _safe(lambda: db.q(
        "SELECT d.id, d.title, d.category, d.mime, d.admin_only, "
        "CASE WHEN d.title LIKE %s THEN 2 ELSE 1 END rank, "
        "SUBSTRING(t.content, GREATEST(1, LOCATE(%s, t.content) - 60), 160) snippet "
        "FROM documents d LEFT JOIN doc_text t ON t.doc_id = d.id "
        "WHERE d.title LIKE %s OR t.content LIKE %s "
        "ORDER BY rank DESC, d.id DESC LIMIT %d", [like, q, like, like, int(limit)]), [])
    return rows


def policy_search(db, query):
    """Restrict search to documents classified as policy-like."""
    rows = doc_search(db, query, 20)
    return [r for r in rows if classify_text((r.get('snippet') or '') + ' ' + (r.get('title') or '')) == 'policy']


def document_intel(db, is_admin):
    """Unclassified documents + category spread for the intel page."""
    docs = _safe(lambda: db.q('SELECT id, title, category, mime FROM documents ORDER BY id DESC LIMIT 200'), [])
    cats = {}
    unclassified = []
    for d in docs:
        c = d.get('category') or ''
        cats[c or '(none)'] = cats.get(c or '(none)', 0) + 1
        if not c:
            unclassified.append(d)
    return {'total': len(docs), 'categories': cats, 'unclassified': unclassified[:20], 'is_admin': is_admin}


# ====================================================================
# 4. ADMINISTRATIVE AUTOMATION (drafts — human approves before sending)
# ====================================================================

def weekly_report_draft(db, allowed):
    parts = ['WEEKLY REPORT DRAFT — auto-prepared %s. Review, edit and approve before sending.' % today()]
    if 'attendance.php' in allowed:
        active = _safe(lambda: int(db.val('SELECT COUNT(*) FROM students WHERE active=1') or 0), 0)
        arrived = _safe(lambda: int(db.val("SELECT COUNT(*) FROM attendance WHERE event_type='in' AND DATE(scanned_at)=CURDATE()") or 0), 0)
        scans = _safe(lambda: int(db.val('SELECT COUNT(*) FROM attendance WHERE scanned_at>=DATE_SUB(CURDATE(), INTERVAL 7 DAY)') or 0), 0)
        parts.append('Attendance: %d of %d active students arrived today; %d gate scans in the last 7 days.' % (arrived, active, scans))
    if 'fees.php' in allowed:
        m1 = today()[:8] + '01'
        month = _safe(lambda: float(db.val('SELECT COALESCE(SUM(amount),0) FROM fee_payments WHERE paid_at>=?', [m1]) or 0), 0.0)
        billed = _safe(lambda: float(db.val('SELECT COALESCE(SUM(amount),0) FROM fee_invoices') or 0), 0.0)
        paid = _safe(lambda: float(db.val('SELECT COALESCE(SUM(amount),0) FROM fee_payments') or 0), 0.0)
        parts.append('Finance: %s collected this month; %s outstanding overall.' % (_money(month), _money(billed - paid)))
    if 'helpdesk.php' in allowed or 'tickets' in allowed:
        n = _safe(lambda: int(db.val("SELECT COUNT(*) FROM tickets WHERE status<>'closed'") or 0), 0)
        parts.append('Helpdesk: %d open ticket(s).' % n)
    risk = students_needing_support(db, 5)
    if risk and ('students.php' in allowed):
        parts.append('Early warning: ' + '; '.join('%s (%s)' % (r['full_name'], r['level']) for r in risk) + '.')
    return '\n\n'.join(parts)


def task_priorities(db, allowed, limit=10):
    """Rank open tickets by age; a deterministic priority hint, not a decision."""
    if not ('helpdesk.php' in allowed or 'tickets' in allowed):
        return []
    rows = _safe(lambda: db.q(
        "SELECT id, subject, status, created_at, DATEDIFF(CURDATE(), created_at) age "
        "FROM tickets WHERE status<>'closed' ORDER BY age DESC LIMIT %d" % int(limit)), [])
    out = []
    for r in rows:
        age = int(r.get('age') or 0)
        level = 'urgent' if age >= 7 else ('high' if age >= 3 else 'normal')
        out.append({'id': r['id'], 'subject': r.get('subject') or '(no subject)',
                    'status': r.get('status'), 'age': age, 'suggested_priority': level})
    return out


def ticket_reply_suggestion(db, ticket_id):
    """Draft a reply from real ticket data; admin/staff edits then sends."""
    t = _safe(lambda: db.q1('SELECT * FROM tickets WHERE id=?', [ticket_id]))
    if not t:
        return None
    return ('Draft reply for ticket #%d "%s" (status %s, open %s day(s)):\n\n'
            'Thank you for reporting this. We have logged your request "%s" and it is currently '
            'marked "%s". A member of the team will follow up. Please reply to this message if the '
            'situation changes.') % (
        t['id'], (t.get('subject') or '(no subject)'), (t.get('status') or 'open'),
        (t.get('created_at') or '')[:10], (t.get('subject') or ''), (t.get('status') or 'open'))


def notice_draft(db, kind='general'):
    """Draft text for a school notice — content is factual placeholders the
    admin must fill in; nothing is sent automatically."""
    open_items = _safe(lambda: int(db.val("SELECT COUNT(*) FROM tickets WHERE status<>'closed'") or 0), 0)
    active = _safe(lambda: int(db.val('SELECT COUNT(*) FROM students WHERE active=1') or 0), 0)
    return ('DRAFT NOTICE (%s) — edit before publishing.\n\n'
            'Dear parents and students,\n\nThis is a drafted %s notice prepared by the AI assistant. '
            'It affects %d active students; the helpdesk currently has %d open ticket(s). '
            'Replace this paragraph with the actual message, then publish from the Notices page.\n\n'
            '— Drafted automatically; requires human approval.') % (kind, kind, active, open_items)
