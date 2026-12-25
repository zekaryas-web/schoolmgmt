"""Phase 11: permission-aware data context.

build_context() assembles the DATA blocks the assistant is allowed to see for
the signed-in user. `allowed` is the caller-provided set of page keys the user
may open (from web.can_open), so this module is testable without a session:
pages the role cannot open produce no data at all — isolation is structural,
not prompt-based.
"""
from . import ai as AI
from sg.phpcompat import today


def _safe(fn, default=''):
    try:
        return fn()
    except Exception:
        return default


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


def build_context(role, allowed, db, extra=None):
    """Returns a list of data blocks for the prompt, strictly per permissions.

    `extra` may carry {'student_id': id} for student/parent self-service or
    {'user_id': id} for a teacher's own classes. A student/parent without a
    linked student record gets NO blocks — isolation stays structural."""
    extra = extra or {}
    blocks = []
    if role in ('student', 'parent'):
        sid = extra.get('student_id')
        if not sid:
            return blocks
        from .ai_intel import student_report
        rep = _safe(lambda: student_report(db, sid), None)
        if rep:
            s = rep['student']
            lines = ['Student: %s (code %s, grade %s).' % (s['full_name'], s['code'], s['grade'])]
            if rep['avg'] is not None:
                lines.append('Recent average: %.1f%% over %d recorded mark(s).' % (rep['avg'], len(rep['marks'])))
                for m in rep['marks'][:8]:
                    try:
                        lines.append('- %s %s: %s/%s (%s)' % (m['exam_date'], m['subject'], m['score'],
                                                              m['max_score'], '%.0f%%' % (float(m['score']) / max(float(m['max_score'] or 1), 1) * 100)))
                    except (TypeError, ValueError, ZeroDivisionError):
                        pass
            if rep['attendance_pct'] is not None:
                lines.append('Approximate attendance last 30 days: %.0f%%.' % rep['attendance_pct'])
            lines.append('Fee balance: %s.' % _money(rep['balance']))
            lines.append('Advisory tips: ' + ' '.join(rep['tips']))
            blocks.append(AI.wrap_data('MY RECORD (own data only)', '\n'.join(lines)))
        return blocks
    if role == 'teacher':
        from .ai_intel import teacher_insights
        rows = _safe(lambda: teacher_insights(db, extra.get('user_id') or 0), [])
        own = [r for r in rows if r['students'] > 0]
        if own:
            blocks.append(AI.wrap_data('MY CLASSES (teacher_classes)',
                'Class averages: ' + '; '.join('%s %s: %s over %d students' % (
                    r['grade'], r['subject'], _pct(r['avg']) if r['avg'] is not None else 'no marks', r['students'])
                    for r in own) + '. Advisory only.'))
    if 'fees.php' in allowed:
        billed = _safe(lambda: float(db.val('SELECT COALESCE(SUM(amount),0) FROM fee_invoices') or 0))
        paid = _safe(lambda: float(db.val('SELECT COALESCE(SUM(amount),0) FROM fee_payments') or 0))
        m1 = today()[:8] + '01'
        month = _safe(lambda: float(db.val('SELECT COALESCE(SUM(amount),0) FROM fee_payments WHERE paid_at>=?', [m1]) or 0))
        blocks.append(AI.wrap_data('FINANCE (fees.php access)',
            'Fees billed total: %s. Collected total: %s. Outstanding: %s. Collected this month: %s.' %
            (_money(billed), _money(paid), _money(billed - paid), _money(month))))
    if 'attendance.php' in allowed:
        active = _safe(lambda: int(db.val('SELECT COUNT(*) FROM students WHERE active=1') or 0))
        arrived = _safe(lambda: int(db.val("SELECT COUNT(*) FROM attendance WHERE event_type='in' AND DATE(scanned_at)=CURDATE()") or 0))
        inside = _safe(lambda: int(db.val('SELECT COUNT(*) FROM students WHERE is_inside=1 AND active=1') or 0))
        week = _safe(lambda: int(db.val('SELECT COUNT(*) FROM attendance WHERE scanned_at>=DATE_SUB(CURDATE(), INTERVAL 7 DAY)') or 0))
        blocks.append(AI.wrap_data('ATTENDANCE (attendance.php access)',
            'Active students: %d. Arrived today: %d (%d%%). On campus now: %d. Gate scans last 7 days: %d.' %
            (active, arrived, round(arrived / max(active, 1) * 100), inside, week)))
    if 'students.php' in allowed and role in ('admin', 'teacher'):
        from sg.insights import survey
        rows = _safe(lambda: survey(), [])
        risk = [r for r in rows if r['level'] in ('at risk', 'watch')][:15]
        if risk:
            lines = ['%s (%s, grade %s): %s' % (r['full_name'], r['level'], r['grade'], r['reasons']) for r in risk]
            blocks.append(AI.wrap_data('EARLY WARNING (students.php access, max 15 rows)',
                                       '%d students flagged.\n' % len(rows) + '\n'.join(lines)))
        top = _safe(lambda: db.q("SELECT s.full_name, s.grade, AVG(m.score / GREATEST(x.max_score,1) * 100) a FROM marks m "
                                 "JOIN exams x ON x.id=m.exam_id JOIN students s ON s.id=m.student_id WHERE s.active=1 "
                                 "GROUP BY s.id, s.full_name, s.grade HAVING a IS NOT NULL ORDER BY a DESC LIMIT 5"), [])
        if top:
            blocks.append(AI.wrap_data('ACADEMIC TOP (students.php access)',
                                       'Top averages: ' + '; '.join('%s (%s) %.1f%%' % (r['full_name'], r['grade'], float(r['a'])) for r in top)))
    if 'inventory.php' in allowed:
        low = _safe(lambda: db.q('SELECT item AS name, qty, min_qty FROM inventory_items WHERE min_qty>0 AND qty<=min_qty ORDER BY qty LIMIT 10'), [])
        if low:
            blocks.append(AI.wrap_data('INVENTORY (inventory.php access)',
                                       'Low stock: ' + '; '.join('%s (%d of %d)' % (r['name'], r['qty'], r['min_qty']) for r in low)))
    return blocks


def suggested_questions(role):
    if role in ('student', 'parent'):
        return ['Explain my latest exam results', 'What time is my next class?']
    if role == 'teacher':
        return ['Which students need support right now?', 'Attendance summary this week', 'Who are my best performing students?']
    if role == 'accountant':
        return ['Outstanding fees?', 'Fees collected this month', 'Low stock items']
    return ['School overview', 'Outstanding fees?', 'Attendance today', 'Students at risk?', 'Low stock?']
