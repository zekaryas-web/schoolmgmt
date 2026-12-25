"""Small helpers that behave like the PHP functions the original app used."""
import re, time, calendar
from datetime import datetime, date, timedelta

_DAYS = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
_MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']


def to_dt(v):
    """Accept datetime, date, 'YYYY-MM-DD', 'YYYY-MM-DD HH:MM:SS' or a unix timestamp."""
    if v is None or v == '':
        return None
    if isinstance(v, datetime):
        return v
    if isinstance(v, date):
        return datetime(v.year, v.month, v.day)
    if isinstance(v, (int, float)):
        return datetime.fromtimestamp(v)
    s = str(v)
    for f in ('%Y-%m-%d %H:%M:%S', '%Y-%m-%d %H:%M', '%Y-%m-%d', '%Y-%m'):
        try:
            return datetime.strptime(s, f)
        except ValueError:
            continue
    return None


def ts(v):
    d = to_dt(v)
    return int(time.mktime(d.timetuple())) if d else 0


def php_date(fmt, v=None):
    """PHP date() for the format letters this app uses."""
    d = to_dt(v) if v is not None else datetime.now()
    if d is None:
        return ''
    out = []; i = 0
    while i < len(fmt):
        c = fmt[i]
        if c == '\\' and i + 1 < len(fmt):
            out.append(fmt[i + 1]); i += 2; continue
        h12 = d.hour % 12 or 12
        m = {
            'd': '%02d' % d.day, 'j': str(d.day), 'D': _DAYS[d.weekday()][:3], 'l': _DAYS[d.weekday()],
            'N': str(d.isoweekday()), 'w': str(d.isoweekday() % 7),
            'm': '%02d' % d.month, 'n': str(d.month), 'M': _MONTHS[d.month - 1][:3], 'F': _MONTHS[d.month - 1],
            'Y': '%04d' % d.year, 'y': '%02d' % (d.year % 100), 't': str(calendar.monthrange(d.year, d.month)[1]),
            'H': '%02d' % d.hour, 'G': str(d.hour), 'h': '%02d' % h12, 'g': str(h12),
            'i': '%02d' % d.minute, 's': '%02d' % d.second, 'A': 'AM' if d.hour < 12 else 'PM', 'a': 'am' if d.hour < 12 else 'pm',
            'c': d.strftime('%Y-%m-%dT%H:%M:%S'),
        }.get(c)
        out.append(m if m is not None else c); i += 1
    return ''.join(out)


def today(): return datetime.now().strftime('%Y-%m-%d')
def now_s(): return datetime.now().strftime('%Y-%m-%d %H:%M:%S')
def days_ago(n): return (datetime.now() - timedelta(days=n)).strftime('%Y-%m-%d')


def add_months(first_of_month, n):
    d = to_dt(first_of_month)
    y, m = divmod(d.year * 12 + d.month - 1 + n, 12)
    return datetime(y, m + 1, 1)


def valid_date(d):
    if not isinstance(d, str) or not re.fullmatch(r'\d{4}-\d\d-\d\d', d):
        return False
    try:
        datetime.strptime(d, '%Y-%m-%d'); return True
    except ValueError:
        return False


_EMAIL = re.compile(r"^[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]+@[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?(?:\.[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?)+$")
def valid_email(s): return bool(s) and len(s) <= 254 and bool(_EMAIL.match(s))


def normalize_phone(p):
    p = re.sub(r'[^\d+]', '', (p or '').strip())
    if p == '':
        return ''
    if re.fullmatch(r'0\d{9}', p):
        return '+251' + p[1:]
    if re.fullmatch(r'251\d{9}', p):
        return '+' + p
    return p


def csv_cell(v):
    v = '' if v is None else str(v)
    return "'" + v if re.match(r'^[=+\-@\t\r]', v) else v


def grade_letter(pct):
    """Letter for a percentage, from the institution grading scale
    (settings 'grading', managed on the Settings page); falls back to the
    default scale (which matches every historical grade) if unset."""
    try:
        from .academic_core import grade_letter as _gl
        return _gl(pct)
    except Exception:
        for mn, l in ((90, 'A'), (80, 'B'), (70, 'C'), (60, 'D'), (50, 'E')):
            if pct >= mn:
                return l
        return 'F'


def num_fmt(v, dec=2, thousands=','):
    return f'{float(v):,.{dec}f}'.replace(',', thousands) if thousands != ',' else f'{float(v):,.{dec}f}'


def trim_zeros(v):
    s = f'{float(v):.2f}'
    return s.rstrip('0').rstrip('.')
