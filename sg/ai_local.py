"""Phase 11: local analyst — deterministic, database-computed answers.

When no AI provider is configured (or the provider fails), these functions
answer common questions by querying the real database. Nothing here is fake:
every number comes from SQL, and the answer states where it came from.
`answer_intent` is pure (db is a parameter) and unit-tested.
"""
from .phpcompat import today


def _money(v):
    try:
        return '{:,.2f}'.format(float(v or 0))
    except (TypeError, ValueError):
        return '0.00'


def intents():
    return {
        'outstanding fees': ['outstanding', 'owe', 'unpaid', 'balance', 'debt'],
        'fees collected': ['collected', 'collection', 'paid today', 'revenue', 'payments'],
        'attendance today': ['attendance today', 'arrived', 'present today', 'scans today', 'absent today', 'no-show', 'not arrived'],
        'at risk students': ['at risk', 'early warning', 'struggling', 'dropout', 'warning'],
        'top students': ['top student', 'best student', 'highest average', 'top 10', 'best performing'],
        'scans this week': ['scans this week', 'gate this week', 'traffic'],
        'inventory low': ['low stock', 'inventory low', 'running out'],
        'school overview': ['overview', 'summary', 'how many students', 'staff count', 'how is the school'],
    }


def answer_intent(text, db):
    """Match the question to an intent and compute the answer from `db`.
    Returns None when no intent matches (so the caller can say so honestly)."""
    t = (text or '').lower()
    def has_any(*words):
        return any(w in t for w in words)
    try:
        if has_any(*intents()['outstanding fees']):
            billed = float(db.val('SELECT COALESCE(SUM(amount),0) FROM fee_invoices') or 0)
            paid = float(db.val('SELECT COALESCE(SUM(amount),0) FROM fee_payments') or 0)
            try:
                n = int(db.val("SELECT COUNT(*) FROM (SELECT i.student_id, SUM(i.amount) b, COALESCE(SUM(p.p),0) pp FROM fee_invoices i "
                               "LEFT JOIN (SELECT student_id, SUM(amount) p FROM fee_payments GROUP BY student_id) p ON p.student_id=i.student_id "
                               "GROUP BY i.student_id HAVING b > pp) x") or 0)
            except Exception:
                n = 0
            return 'Outstanding fees right now: %s across %d student(s). Billed in total: %s; collected: %s. Source: fee_invoices and fee_payments, computed locally just now.' % (
                _money(billed - paid), n, _money(billed), _money(paid))
        if has_any(*intents()['fees collected']):
            m1 = today()[:8] + '01'
            month = float(db.val('SELECT COALESCE(SUM(amount),0) FROM fee_payments WHERE paid_at>=?', [m1]) or 0)
            day = float(db.val('SELECT COALESCE(SUM(amount),0) FROM fee_payments WHERE DATE(paid_at)=CURDATE()') or 0)
            return 'Fees collected: %s this month, %s today. Source: fee_payments, computed locally.' % (_money(month), _money(day))
        if has_any(*intents()['attendance today']):
            active = int(db.val('SELECT COUNT(*) FROM students WHERE active=1') or 0)
            arrived = int(db.val("SELECT COUNT(*) FROM attendance WHERE event_type='in' AND DATE(scanned_at)=CURDATE()") or 0)
            inside = int(db.val('SELECT COUNT(*) FROM students WHERE is_inside=1 AND active=1') or 0)
            return ('Attendance today: %d of %d active students have arrived (%d%%). %d are on campus now. '
                    'Source: attendance table, computed locally.' % (arrived, active, round(arrived / max(active, 1) * 100), inside))
        if has_any(*intents()['at risk students']):
            from .insights import survey
            rows = survey()
            n_risk = [r for r in rows if r['level'] == 'at risk']
            names = '; '.join('%s (%s)' % (r['full_name'], r['reasons']) for r in n_risk[:5])
            return 'Early-warning model: %d student(s) at risk, %d on watch.%s Source: live attendance, marks, fees and discipline data.' % (
                len(n_risk), sum(1 for r in rows if r['level'] == 'watch'),
                (' Highest risk: ' + names + '.') if names else '')
        if has_any(*intents()['top students']):
            rows = db.q("SELECT s.full_name, s.grade, AVG(m.score / GREATEST(x.max_score,1) * 100) a FROM marks m "
                        "JOIN exams x ON x.id=m.exam_id JOIN students s ON s.id=m.student_id WHERE s.active=1 "
                        "GROUP BY s.id, s.full_name, s.grade HAVING a IS NOT NULL ORDER BY a DESC LIMIT 5")
            if not rows:
                return 'No marks are recorded yet, so there is no ranking to show.'
            return 'Top students by average mark: ' + '; '.join('%s (%s) %.1f%%' % (r['full_name'], r['grade'], float(r['a'])) for r in rows) + '.'
        if has_any(*intents()['scans this week']):
            n = int(db.val('SELECT COUNT(*) FROM attendance WHERE scanned_at>=DATE_SUB(CURDATE(), INTERVAL 7 DAY)') or 0)
            ins = int(db.val("SELECT COUNT(*) FROM attendance WHERE scanned_at>=DATE_SUB(CURDATE(), INTERVAL 7 DAY) AND event_type='in'") or 0)
            return 'Gate scans in the last 7 days: %d (%d arrivals). Source: attendance table.' % (n, ins)
        if has_any(*intents()['inventory low']):
            rows = db.q('SELECT item AS name, qty, min_qty FROM inventory_items WHERE min_qty>0 AND qty<=min_qty ORDER BY qty LIMIT 8')
            if not rows:
                return 'No inventory item is at or below its minimum right now.'
            return 'Low stock: ' + '; '.join('%s (%d left, minimum %d)' % (r['name'], r['qty'], r['min_qty']) for r in rows) + '.'
        if has_any(*intents()['school overview']):
            active = int(db.val('SELECT COUNT(*) FROM students WHERE active=1') or 0)
            staff = int(db.val('SELECT COUNT(*) FROM users') or 0)
            inside = int(db.val('SELECT COUNT(*) FROM students WHERE is_inside=1 AND active=1') or 0)
            billed = float(db.val('SELECT COALESCE(SUM(amount),0) FROM fee_invoices') or 0)
            paid = float(db.val('SELECT COALESCE(SUM(amount),0) FROM fee_payments') or 0)
            return ('School overview: %d active students, %d staff accounts, %d on campus now. '
                    'Fees: %s billed, %s collected, %s outstanding. Source: live database.' %
                    (active, staff, inside, _money(billed), _money(paid), _money(billed - paid)))
    except Exception as x:
        return 'The local analyst could not compute that (%s).' % type(x).__name__
    return None


def local_answer(text):
    """DB-backed wrapper around answer_intent."""
    from . import db
    return answer_intent(text, db)
