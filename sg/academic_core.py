"""Phase 4: academic core — configurable grading, GPA/CGPA, ranking,
timetable free-slot suggestions, duplicate detection and AI question
generation (provider-backed, teacher-reviewed; never auto-published).

Pure functions take their data as parameters so every calculation is
unit-tested without a database. Institutional rules come from settings
(key 'grading') instead of hardcoded assumptions.
"""
import json
import re

from .cfg import cfg
from . import ai as AI

# Default scale = the scale the system has always used, so historical
# records keep the same letters and GPA points.
DEFAULT_SCALE = [
    {'min': 90, 'letter': 'A', 'points': 4.0},
    {'min': 80, 'letter': 'B', 'points': 3.5},
    {'min': 70, 'letter': 'C', 'points': 3.0},
    {'min': 60, 'letter': 'D', 'points': 2.5},
    {'min': 50, 'letter': 'E', 'points': 2.0},
    {'min': 0, 'letter': 'F', 'points': 0.0},
]


def grading_scale():
    """The institution's grading scale from settings; falls back to the
    default scale if unset or malformed."""
    v = cfg('grading')
    out = []
    if isinstance(v, dict):
        rows = v.get('scale')
        if isinstance(rows, list):
            for r in rows:
                try:
                    out.append({'min': float(r['min']), 'letter': str(r['letter'])[:4],
                                'points': float(r['points'])})
                except (KeyError, TypeError, ValueError):
                    return DEFAULT_SCALE
    return out or DEFAULT_SCALE


def grade_letter(pct, scale=None):
    s = scale if scale is not None else grading_scale()
    for row in sorted(s, key=lambda r: -r['min']):
        if float(pct) >= row['min']:
            return row['letter']
    return 'F'


def grade_points(pct, scale=None):
    s = scale if scale is not None else grading_scale()
    for row in sorted(s, key=lambda r: -r['min']):
        if float(pct) >= row['min']:
            return row['points']
    return 0.0


def gpa(pcts, scale=None):
    """Unweighted GPA over subject percentages; None with no data."""
    p = [float(x) for x in pcts if x is not None]
    if not p:
        return None
    return round(sum(grade_points(x, scale) for x in p) / len(p), 2)


def cgpa(term_gpas, weights=None):
    """CGPA = weighted mean of term GPAs. `weights` default equal."""
    vals = [float(x) for x in term_gpas if x is not None]
    if not vals:
        return None
    w = [float(x) for x in (weights or [1.0] * len(vals))]
    tot = sum(w)
    if tot <= 0:
        return None
    return round(sum(v * wi for v, wi in zip(vals, w)) / tot, 2)


def rank(rows, key):
    """Assign competition ranks (1,1,3…) by descending `key` over dicts.
    Returns a new list; input untouched."""
    ordered = sorted(rows, key=lambda r: -float(r[key]))
    out = []
    prev = None
    for i, r in enumerate(ordered, 1):
        rk = i if prev is None or float(r[key]) < prev else out[-1]['rank']
        prev = float(r[key])
        d = dict(r)
        d['rank'] = rk
        out.append(d)
    return out


# ---------------- timetable: free-slot suggestions ----------------

def _overlap(a_start, a_end, b_start, b_end):
    return a_start < b_end and b_start < a_end


def free_slots(occupied, day, start='08:00', end='17:00', step_min=60, min_block=60):
    """Pure alternative-slot finder. `occupied` is a list of dicts with
    day/start/end keys (and optional room/teacher) — the caller passes only
    the rows relevant to the class/teacher/room being planned, so a suggested
    slot is free for ALL of them. Returns [{'start','end'}…]"""
    try:
        lo = _hm(start)
        hi = _hm(end)
        step = int(step_min)
        minb = int(min_block)
    except (TypeError, ValueError):
        return []
    if hi <= lo or step <= 0 or minb <= 0:
        return []
    busy = []
    for o in occupied or []:
        if str(o.get('day')) != str(day):
            continue
        try:
            busy.append((_hm(o['start']), _hm(o['end'])))
        except (KeyError, TypeError, ValueError):
            continue
    out = []
    t = lo
    while t + minb <= hi:
        if not any(_overlap(t, t + minb, bs, be) for bs, be in busy):
            out.append({'start': _s(t), 'end': _s(t + minb)})
        t += step
    return out


def _hm(s):
    h, m = str(s).split(':')[:2]
    return int(h) * 60 + int(m)


def _s(v):
    return '%02d:%02d' % (v // 60, v % 60)


# ---------------- question bank: duplicates + difficulty ----------------

def _norm(text):
    return re.sub(r'[^a-z0-9 ]', '', (text or '').lower()).split()


def similarity(a, b):
    """Jaccard similarity of normalised word sets, 0..1."""
    sa, sb = set(_norm(a)), set(_norm(b))
    if not sa or not sb:
        return 0.0
    return len(sa & sb) / len(sa | sb)


def find_duplicate(question, existing, threshold=0.85):
    """Returns the first near-duplicate (dict) from `existing` rows
    (each with a 'question' key), or None."""
    for r in existing or []:
        if similarity(question, r.get('question') or '') >= threshold:
            return r
    return None


def estimate_difficulty(question, options=()):
    """Heuristic difficulty estimate, clearly labelled as a heuristic:
    longer questions, numbers/data and more plausible (similar) distractors
    push toward 'hard'. Returns 'easy' | 'medium' | 'hard'."""
    words = len(_norm(question))
    score = 0
    if words > 25:
        score += 1
    if words > 45:
        score += 1
    if re.search(r'\d', question or ''):
        score += 1
    opts = [(o or '').strip() for o in options if (o or '').strip()]
    if len(opts) >= 4:
        lens = [len(_norm(o)) for o in opts]
        spread = (max(lens) - min(lens)) if lens else 0
        if spread <= 2:
            score += 1
    return 'easy' if score <= 1 else ('medium' if score == 2 else 'hard')


# ---------------- AI question generation (provider-backed) ----------------

def generate_questions(material, subject='', grade='', difficulty='medium', count=5, username=''):
    """Draft MCQs from learning material using the configured provider.
    Returns (questions, None) on success or (None, honest_reason).
    Every returned question is a DRAFT: status Pending until a teacher
    approves it — nothing here publishes anything."""
    text = (material or '').strip()
    if len(text) < 80:
        return None, 'Provide the learning material (at least a paragraph) to draft questions from.'
    if not AI.provider_ready():
        return None, 'No AI provider is configured (AI assistant page). Question drafting needs one; nothing was faked.'
    try:
        count = max(1, min(10, int(count)))
    except (TypeError, ValueError):
        count = 5
    prompt = (
        'From the LEARNING MATERIAL below draft %d multiple-choice questions for %s %s. '
        'Difficulty target: %s. Reply with ONLY a JSON array, each item '
        '{"question": str, "opt_a": str, "opt_b": str, "opt_c": str, "opt_d": str, "correct": "A"|"B"|"C"|"D"}. '
        'Distractors must be plausible; the correct letter must be right.\n\n%s' % (
            count, grade or 'the class', subject or '', difficulty,
            AI.wrap_data('LEARNING MATERIAL', text[:8000])))
    ok, answer, detail = AI.ask_provider(prompt, [], username=username)
    if not ok:
        return None, 'The provider could not draft questions (%s).' % detail
    try:
        m = re.search(r'\[.*\]', answer, re.S)
        items = json.loads(m.group(0) if m else answer)
    except (ValueError, AttributeError):
        return None, 'The provider reply was not valid JSON; nothing was saved. Try again.'
    out = []
    for it in items[:count]:
        try:
            q = str(it['question']).strip()[:500]
            correct = str(it['correct']).strip().upper()[:1]
            if not q or correct not in 'ABCD':
                continue
            out.append({'question': q,
                        'opt_a': str(it.get('opt_a', ''))[:200], 'opt_b': str(it.get('opt_b', ''))[:200],
                        'opt_c': str(it.get('opt_c', ''))[:200], 'opt_d': str(it.get('opt_d', ''))[:200],
                        'correct': correct,
                        'difficulty': estimate_difficulty(q, [it.get('opt_%s' % correct)] )})
        except (KeyError, TypeError, ValueError):
            continue
    if not out:
        return None, 'The provider reply contained no usable questions; nothing was saved.'
    return out, None


# ---------------- academic warnings ----------------

def warning_reasons(avg_pct, attendance_pct, balance):
    """Advisory academic-warning reasons; a human decides any action."""
    out = []
    if avg_pct is not None and avg_pct < 50:
        out.append('Average %s is below the 50%% pass line' % ('%.1f%%' % avg_pct))
    if attendance_pct is not None and attendance_pct < 85:
        out.append('Attendance %s is below 85%%' % ('%.0f%%' % attendance_pct))
    if balance and balance > 0:
        out.append('Outstanding fee balance %s' % '{:,.2f}'.format(balance))
    return out
