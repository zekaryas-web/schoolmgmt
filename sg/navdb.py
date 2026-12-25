"""Menu catalogue tables, filled from menu_spec.py (the source of truth)."""
from . import db
from .menu_spec import MENU_SPEC, MENU_TOP_GROUPS

_done = False


def _rows():
    group_of = {m: i for i, (_, menus) in enumerate(MENU_TOP_GROUPS, 1) for m in menus}
    menus = [(i, group_of[name], name) for i, (name, _) in enumerate(MENU_SPEC, 1)]
    subs = [(i, label, key) for i, (_, items) in enumerate(MENU_SPEC, 1) for label, key in items]
    return menus, [(n, m, label, key) for n, (m, label, key) in enumerate(subs, 1)]


def _stored():
    return [(r['id'], r['menu_id'], r['label'], r['page']) for r in
            db.q('SELECT id, menu_id, label, page FROM nav_submenus ORDER BY id')]


def sync():
    """Rebuilds the four catalogue tables when they differ from the code."""
    global _done
    if _done:
        return
    menus, subs = _rows()
    if _stored() != subs:
        with db.tx():
            for t in ('nav_submenus', 'nav_menus', 'nav_groups', 'app_pages'):
                db.ex('DELETE FROM %s' % t)
            for i, (name, _) in enumerate(MENU_TOP_GROUPS, 1):
                db.ex('INSERT INTO nav_groups(id,name) VALUES(?,?)', [i, name])
            for m in menus:
                db.ex('INSERT INTO nav_menus(id,group_id,name) VALUES(?,?,?)', list(m))
            for key in sorted({s[3] for s in subs}):
                db.ex('INSERT INTO app_pages(page) VALUES(?)', [key])
            for s in subs:
                db.ex('INSERT INTO nav_submenus(id,menu_id,label,page) VALUES(?,?,?,?)', list(s))
    _done = True


def tree():
    """[(menu_name, [(label, page), ...]), ...] read from the tables."""
    sync()
    out = {}
    for r in db.q('SELECT m.name menu, s.label, s.page FROM nav_submenus s JOIN nav_menus m ON m.id=s.menu_id ORDER BY s.id'):
        out.setdefault(r['menu'], []).append((r['label'], r['page']))
    return list(out.items())
