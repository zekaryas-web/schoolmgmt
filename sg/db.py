"""MySQL access (PyMySQL). One connection per thread; rows come back as dicts.
Dates and times are returned as text ('2026-12-18 08:30:00') and DECIMAL values as floats, like the PHP version."""
import logging, os, re, threading
import pymysql
from pymysql import converters
from pymysql.constants import FIELD_TYPE
from . import cfg as C

IntegrityError = pymysql.err.IntegrityError
DBError = pymysql.MySQLError

_conv = converters.conversions.copy()
for _t in (FIELD_TYPE.DATETIME, FIELD_TYPE.TIMESTAMP, FIELD_TYPE.DATE, FIELD_TYPE.TIME, FIELD_TYPE.NEWDATE):
    _conv[_t] = lambda v: v if isinstance(v, str) else (v.decode() if isinstance(v, bytes) else v)
_conv[FIELD_TYPE.NEWDECIMAL] = float
_conv[FIELD_TYPE.DECIMAL] = float

log = logging.getLogger('sg.db')
_local = threading.local()
_schema_lock = threading.Lock()
_schema_done = False

SCHEMA_FILES = [('schema_v%d.sql' % n, '.schema_v%d' % n) for n in range(2, 27)]


def _connect():
    d = C.cfg('db')
    return pymysql.connect(host=d['host'], port=int(d.get('port', 3306)), user=d['user'], password=d['pass'], database=d['name'],
                           charset=d.get('charset', 'utf8mb4'), cursorclass=pymysql.cursors.DictCursor, autocommit=True,
                           conv=_conv, connect_timeout=8, init_command="SET time_zone = '%s'" % _offset())


def _offset():
    import time
    off = -time.timezone if not time.localtime().tm_isdst else -time.altzone
    sign = '+' if off >= 0 else '-'
    off = abs(off)
    return '%s%02d:%02d' % (sign, off // 3600, (off % 3600) // 60)


def conn():
    c = getattr(_local, 'conn', None)
    if c is None or not c.open:
        c = _local.conn = _connect()
        ensure_tables()
    else:
        try:
            c.ping(reconnect=True)
        except Exception:
            c = _local.conn = _connect()
    return c


def close():
    c = getattr(_local, 'conn', None)
    if c is not None:
        try: c.close()
        except Exception: pass
    _local.conn = None


def _prep(sql, params):
    if params:
        return sql.replace('%', '%%').replace('?', '%s'), tuple(params)
    return sql, None


def q(sql, params=()):
    """All rows as a list of dicts."""
    s, p = _prep(sql, params)
    with conn().cursor() as cur:
        cur.execute(s, p)
        return list(cur.fetchall())


def q1(sql, params=()):
    r = q(sql, params)
    return r[0] if r else None


def val(sql, params=(), default=None):
    r = q1(sql, params)
    if not r:
        return default
    return next(iter(r.values()))


def col(sql, params=()):
    return [next(iter(r.values())) for r in q(sql, params)]


def ex(sql, params=()):
    """Run a statement; returns the new row id for INSERT."""
    s, p = _prep(sql, params)
    with conn().cursor() as cur:
        cur.execute(s, p)
        return cur.lastrowid


def exn(sql, params=()):
    """Run a statement; returns the number of rows changed."""
    s, p = _prep(sql, params)
    with conn().cursor() as cur:
        return cur.execute(s, p)


class tx:
    """with tx(): ...  commits on success and rolls back on any error."""
    def __enter__(self):
        conn().begin(); return self
    def __exit__(self, et, ev, tb):
        c = conn()
        if et is None: c.commit()
        else: c.rollback()
        return False


# MySQL error numbers meaning "already there": table, column, index
_ALREADY_DONE = (1050, 1060, 1061)


def _portable(stmt):
    """MySQL 8 rejects ADD COLUMN / CREATE INDEX IF NOT EXISTS (MariaDB accepts them).
    Drop the clause; a repeat then reports 1060/1061, which is ignored."""
    stmt = re.sub(r'(?i)\b(ADD\s+COLUMN)\s+IF\s+NOT\s+EXISTS\b', r'\1', stmt)
    return re.sub(r'(?i)\b(CREATE\s+INDEX)\s+IF\s+NOT\s+EXISTS\b', r'\1', stmt)


def _skip_role_enum(cur, stmt):
    """Old files narrow users.role to an ENUM. On a database that already has the
    VARCHAR column, re-running them could wipe newer roles, so skip them."""
    if not re.match(r'(?i)ALTER TABLE users MODIFY role ENUM', stmt):
        return False
    try:
        cur.execute("SELECT DATA_TYPE t FROM information_schema.columns "
                    "WHERE table_schema=DATABASE() AND table_name='users' AND column_name='role'")
        row = cur.fetchone()
        return bool(row) and str(row['t']).lower() == 'varchar'
    except Exception:
        return False


def ensure_tables():
    """Creates the tables of the added modules once (schema_v2 ... schema_v12). Safe to run again."""
    global _schema_done
    if _schema_done:
        return
    with _schema_lock:
        if _schema_done:
            return
        _schema_done = True          # set first so nested conn() calls do not recurse
        c = _local.conn
        for fname, mark in SCHEMA_FILES:
            m = os.path.join(C.STORAGE, mark)
            if os.path.isfile(m) or not os.path.isfile(os.path.join(C.ROOT, fname)):
                continue
            try:
                with open(os.path.join(C.ROOT, fname), encoding='utf-8') as f:
                    sql = f.read()
                sql = re.sub(r'^--.*$', '', sql, flags=re.M)
                failed = 0
                with c.cursor() as cur:
                    for stmt in (x.strip() for x in sql.split(';')):
                        if not stmt or _skip_role_enum(cur, stmt):
                            continue
                        try:
                            cur.execute(_portable(stmt))
                        except Exception as x:
                            if x.args and x.args[0] in _ALREADY_DONE:
                                continue
                            failed += 1
                            log.warning('%s: statement failed: %s | %s', fname, x, ' '.join(stmt.split())[:120])
                            if os.environ.get('SG_DEBUG_SCHEMA'):
                                raise
                if not failed:            # otherwise try again on the next start
                    with open(m, 'w') as f:
                        f.write(C.__name__)
            except Exception as x:
                log.error('%s not applied (was schema.sql imported?): %s', fname, x)
