"""v20: operations pages — Integrations panel, Live class builder, Shop, Canteen.

Every action here talks to the real tables (products/orders, canteen_items,
canteen_orders, online_classes, integration_log) and to the real external
APIs in sg/integrations.py.
"""
import re
from datetime import date

from flask import request, redirect

from ..web import app, page, render, user, flash, money, audit
from .. import db
from ..cfg import cfg, save_settings
from ..phpcompat import valid_date, now_s, today
from .. import integrations as INT


def _stats(*cells):
    from markupsafe import Markup, escape
    return Markup('<div class="stats">' + ''.join(
        '<div><b%s>%s</b><span>%s</span></div>' % (' class="bad"' if bad else '', escape(v), lab)
        for v, lab, bad in cells) + '</div>')


# ---------------- Integrations ----------------

@page('integrations.php')
def integrations():
    if user()['role'] != 'admin':
        flash('Only an admin can manage integrations.', True)
        return redirect('/')
    f = request.form
    if request.method == 'POST':
        act = f.get('action', '')
        try:
            if act.startswith('test_'):
                name = act[5:]
                ok, detail = INT.run_test(name)
                flash('%s: %s' % ('Test passed' if ok else 'Test failed', detail), not ok)
            elif act == 'save_bbb':
                save_settings({'bbb': {'url': (f.get('url') or '').strip(), 'secret': (f.get('secret') or '').strip()}})
                flash('BigBlueButton settings saved. Run the test to confirm.')
            elif act == 'save_zoom':
                save_settings({'zoom': {'account_id': (f.get('account_id') or '').strip(), 'client_id': (f.get('client_id') or '').strip(),
                                        'client_secret': (f.get('client_secret') or '').strip(), 'join_before_host': bool(f.get('jbh'))}})
                flash('Zoom settings saved. Run the test to confirm.')
            elif act == 'save_wa':
                save_settings({'whatsapp': {'token': (f.get('token') or '').strip(), 'phone_id': (f.get('phone_id') or '').strip()}})
                flash('WhatsApp Cloud API settings saved. Run the test to confirm.')
            elif act == 'save_pay':
                save_settings({'payment': {'provider': (f.get('provider') or 'Chapa').strip()[:40],
                                           'base_url': (f.get('base_url') or 'https://api.chapa.co').strip(),
                                           'secret': (f.get('secret') or '').strip()}})
                flash('Payment gateway settings saved. Run the test to confirm.')
            elif act == 'save_moodle':
                save_settings({'moodle': {'url': (f.get('url') or '').strip(), 'token': (f.get('token') or '').strip()}})
                flash('Moodle settings saved. Run the test to confirm (and see the Moodle page for CSV exports).')
            elif act == 'clear_log' :
                db.ex('DELETE FROM integration_log')
                flash('Integration log cleared.')
            audit('integrations: ' + act)
        except Exception as x:
            flash('Failed: %s' % x, True)
        return redirect('/integrations')

    def st(key):
        v = cfg(key) or {}
        return v if isinstance(v, dict) else {}
    bbb, zoom, wa, mood = st('bbb'), st('zoom'), st('whatsapp'), st('moodle')
    pay = st('payment')
    configured = {
        'BigBlueButton': bool(bbb.get('url') and bbb.get('secret')),
        'Zoom': bool(zoom.get('account_id') and zoom.get('client_id') and zoom.get('client_secret')),
        'WhatsApp': bool(wa.get('token') and wa.get('phone_id')),
        'Moodle': bool(mood.get('url') and mood.get('token')),
        'Payment gateway': bool(pay.get('secret')),
    }
    try:
        logs = db.q('SELECT * FROM integration_log ORDER BY id DESC LIMIT 50')
    except db.DBError:
        logs = []
    last = {}
    for r in logs:
        last.setdefault(r['name'], r)
    return render('integrations.html', 'Integrations', 'integrations.php',
                  bbb=bbb, zoom=zoom, wa=wa, mood=mood, pay=pay, configured=configured, logs=logs, last=last)


# ---------------- Live class builder ----------------

@page('liveclass.php')
def liveclass():
    grades = db.col("SELECT DISTINCT grade FROM students WHERE active=1 AND grade<>'' ORDER BY grade")
    if request.method == 'POST':
        f = request.form
        act = f.get('action', '')
        try:
            title = (f.get('title') or '').strip()[:150]
            platform = f.get('platform', 'Zoom')
            if platform not in ('Zoom', 'BigBlueButton', 'Google Meet', 'Microsoft Teams', 'Other'):
                platform = 'Other'
            if not title:
                raise ValueError('Enter a title for the class.')
            d = (f.get('class_date') or '').strip()
            if d and not valid_date(d):
                raise ValueError('Enter a valid date.')
            tm = (f.get('class_time') or '').strip()
            if tm and not re.match(r'^[0-2][0-9]:[0-5][0-9]$', tm):
                raise ValueError('Enter the time as HH:MM.')
            grade = (f.get('grade') or '').strip()
            if act == 'create':
                link, note = '', ''
                if platform == 'Zoom':
                    if d and tm:
                        st = '%sT%s:00' % (d, tm)
                    else:
                        st = None   # an instant meeting
                    link, mid = INT.zoom_create(title, st, f.get('duration') or 60)
                    if not link:
                        raise ValueError('Zoom refused: %s' % mid)
                    note = 'Zoom meeting #%s created.' % mid
                elif platform == 'BigBlueButton':
                    link, mid = INT.bbb_create(title, f.get('duration') or 60)
                    if not link:
                        raise ValueError('BigBlueButton refused: %s' % mid)
                    note = 'BigBlueButton room created.'
                else:
                    link = (f.get('link') or '').strip()[:250]
                    ok, detail = INT.link_check(link)
                    if not ok:
                        raise ValueError(detail)
                    note = detail
                db.ex('INSERT INTO online_classes(title,platform,meeting_url,class_date,class_time,grade,teacher,status,created_by,created_at) '
                      'VALUES(?,?,?,?,?,?,?,?,?,?)',
                      [title, platform, link, d or None, tm, grade, user()['username'], 'Scheduled', user()['username'], now_s()])
                audit('live class created on %s: %s' % (platform, title))
                flash('%s %s' % (note, 'Link: ' + link if link else ''))
            elif act == 'delete':
                db.ex('DELETE FROM online_classes WHERE id=?', [int(f.get('id') or 0)])
                flash('Session removed.')
        except ValueError as x:
            flash(str(x), True)
        except db.DBError:
            app.logger.exception('liveclass failed')
            flash('Database error. Nothing was saved.', True)
        return redirect('/liveclass')
    try:
        rows = db.q('SELECT * FROM online_classes ORDER BY id DESC LIMIT 100')
    except db.DBError:
        rows = []
    return render('liveclass.html', 'Live class builder', 'liveclass.php', grades=grades, rows=rows)


# ---------------- Shop (e-commerce back office) ----------------

@page('shop.php')
def shop():
    is_admin = user()['role'] == 'admin'
    if request.method == 'POST':
        f = request.form; act = f.get('action', '')
        try:
            if act == 'save_product':
                name = (f.get('name') or '').strip()[:120]
                if not name:
                    raise ValueError('Enter the product name.')
                try:
                    price = round(float(f.get('price') or 0), 2)
                    stock = max(0, int(f.get('stock') or 0))
                except ValueError:
                    raise ValueError('Price and stock must be numbers.')
                db.ex('INSERT INTO products(name,price,stock) VALUES(?,?,?)', [name, price, stock])
                flash('Product saved.')
            elif act == 'restock':
                try:
                    d = int(f.get('delta') or 0)
                except ValueError:
                    d = 0
                db.ex('UPDATE products SET stock=GREATEST(0, stock+?) WHERE id=?', [d, int(f.get('id') or 0)])
                flash('Stock updated.')
            elif act == 'order_status':
                s = f.get('status', '')
                if s not in ('New', 'Paid', 'Delivered', 'Cancelled'):
                    raise ValueError('Unknown status.')
                db.ex('UPDATE orders SET status=? WHERE id=?', [s, int(f.get('id') or 0)])
                flash('Order marked %s.' % s)
            elif act == 'delete_product' and is_admin:
                db.ex('DELETE FROM products WHERE id=?', [int(f.get('id') or 0)])
                flash('Product removed.')
            elif act == 'delete_order' and is_admin:
                db.ex('DELETE FROM orders WHERE id=?', [int(f.get('id') or 0)])
                flash('Order removed.')
            else:
                raise ValueError('Unknown action.')
            audit('shop: ' + act)
        except ValueError as x:
            flash(str(x), True)
        except db.DBError:
            app.logger.exception('shop failed')
            flash('Database error. Nothing was saved.', True)
        return redirect('/shop')
    month = today()[:8] + '01'
    try:
        products = db.q('SELECT * FROM products ORDER BY name')
        orders = db.q('SELECT o.*, s.code, s.full_name, p.name product FROM orders o '
                      'LEFT JOIN students s ON s.id=o.student_id LEFT JOIN products p ON p.id=o.product_id ORDER BY o.id DESC LIMIT 200')
        sold_m = float(db.val("SELECT COALESCE(SUM(amount),0) FROM orders WHERE status IN ('Paid','Delivered') AND created_at>=?", [month]) or 0)
        open_o = int(db.val("SELECT COUNT(*) FROM orders WHERE status='New'") or 0)
    except db.DBError:
        products, orders, sold_m, open_o = [], [], 0.0, 0
    stock_value = sum(float(p['price']) * int(p['stock']) for p in products)
    return render('shop.html', 'Shop', 'shop.php', products=products, orders=orders, is_admin=is_admin,
                  top=_stats((money(sold_m), 'paid this month', False), (open_o, 'orders waiting', open_o > 0),
                             (money(stock_value), 'stock value', False), (len(products), 'products', False)))


# ---------------- Canteen ----------------

_DAYS = ['Every day', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday']
_WD = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']


@page('canteen.php')
def canteen():
    is_admin = user()['role'] == 'admin'
    d = date.today()
    weekday = _WD[d.weekday()]
    if request.method == 'POST':
        f = request.form; act = f.get('action', '')
        try:
            if act == 'save_item':
                item = (f.get('item') or '').strip()[:100]
                if not item:
                    raise ValueError('Enter the item name.')
                try:
                    price = round(float(f.get('price') or 0), 2)
                except ValueError:
                    raise ValueError('The price must be a number.')
                day = f.get('serve_day', 'Every day')
                if day not in _DAYS:
                    day = 'Every day'
                db.ex('INSERT INTO canteen_items(item,price,serve_day,status,created_by,created_at) VALUES(?,?,?,?,?,?)',
                      [item, price, day, 'On sale', user()['username'], now_s()])
                flash('Menu item saved.')
            elif act == 'delete_item' and is_admin:
                db.ex('DELETE FROM canteen_items WHERE id=?', [int(f.get('id') or 0)])
                flash('Menu item removed.')
            elif act == 'item_status':
                s = f.get('status', '')
                if s not in ('On sale', 'Sold out', 'Off'):
                    raise ValueError('Unknown status.')
                db.ex('UPDATE canteen_items SET status=? WHERE id=?', [s, int(f.get('id') or 0)])
                flash('Status updated.')
            elif act == 'order':
                code = (f.get('code') or '').strip().upper()[:40]
                stu = db.q1('SELECT id, full_name FROM students WHERE code=? AND active=1', [code])
                if not stu:
                    raise ValueError('No active student has the ID %r.' % code)
                it = db.q1("SELECT * FROM canteen_items WHERE id=? AND status='On sale'", [int(f.get('item') or 0)])
                if not it:
                    raise ValueError('Choose an item that is on sale.')
                try:
                    qty = max(1, min(20, int(f.get('qty') or 1)))
                except ValueError:
                    qty = 1
                db.ex('INSERT INTO canteen_orders(student_id,item,qty,amount,status,order_day,created_by,created_at) VALUES(?,?,?,?,?,?,?,?)',
                      [stu['id'], it['item'], qty, round(qty * float(it['price']), 2), 'Ordered', today(), user()['username'], now_s()])
                flash('Order for %s recorded: %d x %s = %s.' % (stu['full_name'], qty, it['item'], money(qty * float(it['price']))))
            elif act == 'order_status':
                s = f.get('status', '')
                if s not in ('Ordered', 'Paid', 'Delivered', 'Cancelled'):
                    raise ValueError('Unknown status.')
                db.ex('UPDATE canteen_orders SET status=? WHERE id=?', [s, int(f.get('id') or 0)])
                flash('Order marked %s.' % s)
            elif act == 'delete_order' and is_admin:
                db.ex('DELETE FROM canteen_orders WHERE id=?', [int(f.get('id') or 0)])
                flash('Order removed.')
            else:
                raise ValueError('Unknown action.')
        except ValueError as x:
            flash(str(x), True)
        except db.DBError:
            app.logger.exception('canteen failed')
            flash('Database error. Nothing was saved.', True)
        return redirect('/canteen')
    try:
        items = db.q('SELECT * FROM canteen_items ORDER BY item')
        menu_today = [r for r in items if r['serve_day'] in ('Every day', weekday) and r['status'] == 'On sale']
        orders = db.q('SELECT o.*, s.code, s.full_name FROM canteen_orders o LEFT JOIN students s ON s.id=o.student_id '
                      'ORDER BY o.order_day DESC, o.id DESC LIMIT 200')
        today_orders = int(db.val('SELECT COUNT(*) FROM canteen_orders WHERE order_day=? AND status<>?', [today(), 'Cancelled']) or 0)
        today_sum = float(db.val('SELECT COALESCE(SUM(amount),0) FROM canteen_orders WHERE order_day=? AND status IN (?,?)', [today(), 'Paid', 'Delivered']) or 0)
    except db.DBError:
        items, menu_today, orders, today_orders, today_sum = [], [], [], 0, 0.0
    return render('canteen.html', 'Canteen', 'canteen.php', items=items, menu_today=menu_today, orders=orders,
                  days=_DAYS, weekday=weekday, is_admin=is_admin,
                  top=_stats((today_orders, 'orders today', False), (money(today_sum), 'paid today', False),
                             (len(menu_today), 'on today\'s menu', len(menu_today) == 0)))
