"""The generic page used by the simple modules declared in modules.json (form + list + status + CSV)."""
import copy, csv, io
from markupsafe import Markup, escape
from flask import request, redirect, Response

from ..web import app, page, render, user, flash, MODULES, money
from .. import db
from ..phpcompat import valid_date, today, now_s, php_date, add_months
from datetime import datetime


def _cur(sql, p=()):
    try:
        return db.val(sql, p) or 0
    except db.DBError:
        return 0


def _stats(*cells):
    return '<div class="stats">' + ''.join('<div><b%s>%s</b><span>%s</span></div>' % (' class="bad"' if bad else '', escape(v), lab) for v, lab, bad in cells) + '</div>'


def _expenses_top():
    m1 = datetime.now().strftime('%Y-%m-01'); m2 = add_months(m1, 1).strftime('%Y-%m-%d')
    inc = float(_cur('SELECT COALESCE(SUM(amount),0) FROM fee_payments WHERE paid_at>=? AND paid_at<?', [m1, m2]))
    exp = float(_cur('SELECT COALESCE(SUM(amount),0) FROM expenses WHERE spent_on>=? AND spent_on<?', [m1, m2]))
    h = _stats((money(inc), 'fees collected this month', False), (money(exp), 'expenses this month', False), (money(inc - exp), 'net this month', inc - exp < 0))
    try:
        l = db.q('SELECT category, SUM(amount) a FROM expenses WHERE spent_on>=? AND spent_on<? GROUP BY category ORDER BY a DESC', [m1, m2])
    except db.DBError:
        l = []
    if l:
        h += '<div class="card"><h2>This month by category</h2><table><tbody>' + ''.join('<tr><td>%s</td><td>%s</td></tr>' % (escape(r['category']), escape(money(r['a']))) for r in l) + '</tbody></table></div>'
    return Markup(h)


def _sales_top():
    t = float(_cur("SELECT COALESCE(SUM(amount),0) FROM sales WHERE status='Paid' AND sold_on>=?", [datetime.now().strftime('%Y-%m-01')]))
    return Markup(_stats((money(t), 'paid sales this month', False)))


def _note(text): return lambda: Markup('<div class="card"><p class="muted">%s</p></div>' % escape(text))


TOP = {
    'expenses': _expenses_top,
    'sales': _sales_top,
    'posts': lambda: Markup('<div class="card"><p>Public page (no sign-in): <a href="/blog" target="_blank"><code>/blog</code></a></p></div>'),
    'onlineclass': _note('This page keeps the schedule and the join link of classes held on Zoom, Google Meet, Teams or BigBlueButton. The video call itself runs on that platform; it is not built into this system.'),
    'social': _note('A planner and log. Posts are not sent to the networks automatically; publish them on the platform, then mark them Posted.'),
}
def _budgets_top():
    m1 = datetime.now().strftime('%Y-%m')
    rows = db.q('SELECT category, amount FROM budgets WHERE period=? ORDER BY amount DESC', [m1])
    if not rows: return Markup('<div class="card"><p class="muted">No budgets set for %s yet. Add the first line below.</p></div>' % m1)
    spent = dict((r['category'], float(r['a'])) for r in
                 db.q("SELECT category, SUM(amount) a FROM expenses WHERE spent_on LIKE ? GROUP BY category", [m1 + '-%']))
    h = ['<div class="card"><h2>%s: budget vs actual</h2><table><tbody>' % m1]
    tot_b = tot_s = 0.0
    for r in rows:
        b = float(r['amount']); sp = spent.get(r['category'], 0.0)
        tot_b += b; tot_s += sp
        h.append('<tr><td>%s</td><td>%s spent of %s</td><td>%s</td></tr>' %
                 (escape(r['category']), escape(money(sp)), escape(money(b)),
                  escape('OK' if sp <= b else 'OVER by %s' % money(sp - b))))
    h.append('<tr><td><b>Total</b></td><td><b>%s of %s</b></td><td>%s</td></tr>' %
             (escape(money(tot_s)), escape(money(tot_b)), escape('OK' if tot_s <= tot_b else 'OVER BUDGET')))
    h.append('</tbody></table></div>')
    return Markup(''.join(h))


TOP['budgets'] = _budgets_top


FLAG = {'inventory': lambda r: 'Low stock' if int(r['min_qty']) > 0 and int(r['qty']) <= int(r['min_qty']) else ''}
CALC = {('payroll', 'Net pay'): lambda r: money(float(r['basic']) + float(r['allowances']) - float(r['deductions']))}


def module(stem):
    """A fresh copy of a module declaration with its Python closures filled in."""
    m = copy.deepcopy(MODULES[stem]); m['file'] = stem + '.php'; m['stem'] = stem
    if m.get('top') == '__closure__': m['top'] = TOP[stem]
    if m.get('flag') == '__closure__': m['flag'] = FLAG[stem]
    for k, v in list((m.get('calc') or {}).items()):
        if v == '__closure__': m['calc'][k] = CALC[(stem, k)]
    for fk, fd in (m.get('fields') or {}).items():
        if fd.get('opts') == '__closure__' and fk == 'pay_month':
            first = datetime.now().strftime('%Y-%m-01')
            fd['opts'] = [add_months(first, -i).strftime('%Y-%m') for i in range(12)]
    return m


def crud_page(m):
    is_admin = user()['role'] == 'admin'
    t = m['table']; f = m['fields']; self_url = '/' + m['stem']
    grades = db.col("SELECT DISTINCT grade FROM students WHERE active=1 AND grade<>'' ORDER BY grade")
    def opts_of(d): return [''] + grades if d.get('opts') == 'grades' else d['opts']
    if request.method == 'POST':
        form = request.form; act = form.get('action', ''); rid = int(form.get('id') or 0)
        try:
            if act == 'delete':
                if not is_admin: raise ValueError('Only an admin can delete.')
                db.ex('DELETE FROM `%s` WHERE id=?' % t, [rid]); flash('Removed.')
            elif act == 'status' and m.get('status'):
                if m.get('status_admin') and not is_admin: raise ValueError('Only an admin can change this.')
                s = form.get('status', '')
                if s not in m['status']: raise ValueError('Unknown status.')
                sql = 'UPDATE `%s` SET `%s`=?' % (t, m['status_col']); p = [s]
                if m.get('note_col'):
                    sql += ', `%s`=?' % m['note_col']; p.append((form.get('note') or '').strip()[:3000])
                    # v24: record the first reply time for the SLA board (tickets)
                    if t == 'tickets' and not db.val('SELECT first_reply_at FROM tickets WHERE id=?', [rid]):
                        sql += ', first_reply_at=?'; p.append(now_s())
                db.ex(sql + ' WHERE id=?', p + [rid]); flash('Updated.')
            elif act == 'adjust' and m.get('adjust'):
                try: d = int(form.get('delta') or 0)
                except ValueError: d = 0
                db.ex('UPDATE `%s` SET `%s`=GREATEST(0, `%s`+?) WHERE id=?' % (t, m['adjust'], m['adjust']), [d, rid]); flash('Stock updated.')
            else:
                cols = []; vals = []
                for k, d in f.items():
                    v = (form.get(k) or '').strip(); lab = d['label']
                    if d.get('req') and v == '': raise ValueError('%s is required.' % lab)
                    if d['type'] == 'date':
                        if v != '' and not valid_date(v): raise ValueError('%s: enter a valid date.' % lab)
                        v = v or None
                    elif d['type'] == 'number':
                        if v != '':
                            try: float(v)
                            except ValueError: raise ValueError('%s must be a number.' % lab)
                        v = 0 if v == '' else max(0, float(v))
                    elif d['type'] == 'student':
                        # v21: a real foreign key — the picker sends the student id and we verify it
                        sid = int(v) if v.isdigit() else 0
                        if sid and not db.q1('SELECT id FROM students WHERE id=? AND active=1', [sid]):
                            raise ValueError('%s: that student was not found.' % lab)
                        if d.get('req') and not sid: raise ValueError('%s is required.' % lab)
                        v = sid or None
                    elif d['type'] == 'select':
                        o = opts_of(d)
                        if v not in o: v = o[0]
                    else:
                        v = v[:3000 if d['type'] == 'textarea' else int(d.get('max', 200))]
                    cols.append('`%s`' % k); vals.append(v)
                cols += ['`created_by`', '`created_at`']; vals += [user()['username'], now_s()]
                db.ex('INSERT INTO `%s`(%s) VALUES(%s)' % (t, ','.join(cols), ','.join(['?'] * len(cols))), vals); flash('Saved.')
        except db.DBError:
            app.logger.exception('module save failed'); flash('Database error. Nothing was saved.', True)
        except ValueError as x:
            flash(str(x), True)
        return redirect(self_url)
    rows = db.q('SELECT * FROM `%s` ORDER BY %s LIMIT 500' % (t, m.get('order', 'id DESC')))
    calc = m.get('calc') or {}
    if 'export' in request.args:
        buf = io.StringIO(); w = csv.writer(buf)
        w.writerow(list(m['cols']) + list(calc.keys()))
        for r in rows:
            w.writerow([("'" + str(v)) if str(v)[:1] in ('=', '+', '-', '@') else v for v in
                        [r.get(c, '') if r.get(c) is not None else '' for c in m['cols']] + [fn(r) for fn in calc.values()]])
        resp = Response('\ufeff' + buf.getvalue(), mimetype='text/csv; charset=utf-8')
        resp.headers['Content-Disposition'] = 'attachment; filename="%s-%s.csv"' % (m['stem'], today()); return resp
    _stu = {}
    def show(r, c):
        v = r.get(c, ''); d = f.get(c)
        v = '' if v is None else v
        if d and d.get('money'): return money(v)
        if d and d['type'] == 'student' and str(v).isdigit():
            sid = int(v)
            if sid not in _stu:
                _stu[sid] = (db.q1('SELECT full_name FROM students WHERE id=?', [sid]) or {}).get('full_name') or ('#%d' % sid)
            return _stu[sid]
        if d and d['type'] == 'textarea':
            s = str(v); return s if len(s) <= 90 else s[:89] + '…'
        return str(v)
    table = []
    for r in rows:
        table.append({'r': r, 'cells': [show(r, c) for c in m['cols']], 'calc': [fn(r) for fn in calc.values()],
                      'flag': m['flag'](r) if m.get('flag') else ''})
    heads = [f.get(c, {}).get('label') or c.replace('_', ' ').capitalize() for c in m['cols']]
    top = m['top']() if m.get('top') else ''
    fields = []
    for k, d in f.items():
        opts = None
        if d['type'] == 'select': opts = opts_of(d)
        elif d['type'] == 'student':
            opts = [(s['id'], '%s (%s)' % (s['full_name'], s['code'])) for s in db.q('SELECT id, full_name, code FROM students WHERE active=1 ORDER BY full_name LIMIT 1000')]
        fields.append((k, d, opts))
    return render('crud.html', m['title'], m['file'], m=m, top=top, fields=fields, heads=heads, calc_heads=list(calc.keys()), table=table, is_admin=is_admin, self_url=self_url)


def register_modules():
    for stem, m in MODULES.items():
        if m.get('bespoke'):
            continue
        def make(stem=stem):
            def view(): return crud_page(module(stem))
            view.__name__ = 'crud_' + stem
            return view
        page(stem + '.php')(make())
