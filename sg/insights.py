"""v21 (Phase 8): early-warning engine — students at academic or attendance risk.

The scoring is a transparent rule-based model (no black box): each signal
contributes points, the reasons are always shown next to the flag so a teacher
can verify them before any decision. `assess()` is pure and unit-tested.
"""
from .phpcompat import today

WEIGHTS = {'attendance': 40, 'marks': 30, 'fees': 15, 'discipline': 15}


def assess(attendance_rate, avg_score, outstanding, discipline_points, n_attendance_days=0):
    """Return (risk 0-100, level, reasons list). Levels: ok / watch / at risk.
    attendance_rate: 0-100 over the last ~30 days (None = no data).
    avg_score: mean percentage across marked work (None = no data)."""
    score = 0
    reasons = []
    if attendance_rate is None or n_attendance_days == 0:
        pass                                  # not enough data — never guess
    elif attendance_rate < 60:
        score += WEIGHTS['attendance']; reasons.append('attended only %.0f%% of the last 30 days' % attendance_rate)
    elif attendance_rate < 80:
        score += WEIGHTS['attendance'] / 2; reasons.append('attendance %.0f%% is below the 80%% target' % attendance_rate)
    if avg_score is None:
        pass
    elif avg_score < 40:
        score += WEIGHTS['marks']; reasons.append('average mark %.0f%%' % avg_score)
    elif avg_score < 50:
        score += WEIGHTS['marks'] / 2; reasons.append('average mark %.0f%% is close to failing' % avg_score)
    if outstanding is not None and outstanding > 0:
        score += WEIGHTS['fees']; reasons.append('outstanding fees')
    if discipline_points >= 15:
        score += WEIGHTS['discipline']; reasons.append('%d discipline point(s) this term' % discipline_points)
    elif discipline_points >= 8:
        score += WEIGHTS['discipline'] / 2; reasons.append('%d discipline point(s)' % discipline_points)
    level = 'at risk' if score >= 50 else ('watch' if score >= 25 else 'ok')
    return int(min(score, 100)), level, reasons


def survey(minimum=1):
    """Assess every active student. Returns a list of dicts for the page.
    Students with no attendance history at all are excluded, not guessed."""
    from . import db
    d30 = today()[:8] + '%02d' % (int(today()[8:10]))  # today's date string
    try:
        students = db.q('SELECT id, code, full_name, grade FROM students WHERE active=1')
        att = dict((r['student_id'], r) for r in db.q(
            "SELECT student_id, COUNT(DISTINCT DATE(scanned_at)) days "
            "FROM attendance WHERE scanned_at>=DATE_SUB(CURDATE(), INTERVAL 30 DAY) AND event_type='in' GROUP BY student_id"))
        marks = dict((r['student_id'], float(r['avg'])) for r in db.q(
            "SELECT student_id, AVG(score / GREATEST(total,1) * 100) avg FROM "
            "(SELECT m.student_id, m.score, COALESCE(x.max_score,100) total FROM marks m JOIN exams x ON x.id=m.exam_id) t "
            "GROUP BY student_id"))
        fees = dict((r['student_id'], float(r['o'])) for r in db.q(
            "SELECT i.student_id, SUM(i.amount) - COALESCE(SUM(p.paid),0) o FROM fee_invoices i "
            "LEFT JOIN (SELECT student_id, SUM(amount) paid FROM fee_payments GROUP BY student_id) p ON p.student_id=i.student_id "
            "GROUP BY i.student_id HAVING o > 0"))
        disc = dict((r['student_id'], int(r['pts'])) for r in db.q(
            "SELECT student_id, SUM(points) pts FROM discipline WHERE incident_date>=DATE_SUB(CURDATE(), INTERVAL 90 DAY) GROUP BY student_id"))
        days_now = int(db.val("SELECT COUNT(DISTINCT DATE(scanned_at)) FROM attendance WHERE scanned_at>=DATE_SUB(CURDATE(), INTERVAL 30 DAY)") or 0)
    except Exception:
        return []
    out = []
    for s in students:
        sid = s['id']
        a = att.get(sid)
        if not a or not a['days']:
            continue
        rate = min(100.0, a['days'] / max(days_now, 1) * 100)
        m = marks.get(sid)
        risk, level, reasons = assess(rate, m, fees.get(sid, 0.0), disc.get(sid, 0), a['days'])
        if risk >= minimum:
            out.append(dict(s, risk=risk, level=level, reasons='; '.join(reasons) or 'no signals',
                            attendance=round(rate), avg='' if m is None else round(m)))
    out.sort(key=lambda r: -r['risk'])
    return out
