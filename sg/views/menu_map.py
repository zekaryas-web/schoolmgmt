"""v23: Menu map — the complete 44-menu specification rendered as a
navigable sitemap. Every submenu links to the real page that provides the
function; the mapping is shown openly. Submenus the signed-in user's role
cannot open are marked "restricted" instead of hidden, so admins can see the
full structure while access control stays enforced on every link."""
from flask import request, redirect

from ..web import app, page, render, user, flash, audit, can_open
from ..navdb import tree


def _grouped():
    """Returns [(menu_name, [(label, key, allowed), ...]), ...] with totals."""
    out = []
    for name, items in tree():
        rows = [(label, key, bool(can_open(key))) for label, key in items]
        out.append((name, rows))
    return out


@page('menu_map.php')
def menu_map():
    me = user()
    groups = _grouped()
    total = sum(len(rows) for _, rows in groups)
    allowed = sum(1 for _, rows in groups for _, _, ok in rows if ok)
    return render('menu_map.html', 'Menu map (44 menus)', 'menu_map.php',
                  groups=groups, total=total, allowed=allowed, roles_allowed=True)
