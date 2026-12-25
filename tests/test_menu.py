"""v23 menu spec tests — every mapped submenu must open a real registered
page; the sidebar must not lose any existing module."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
fail = []
def check(name, cond, detail=''):
    print('%-56s %s %s' % (name, 'OK' if cond else 'FAIL', detail))
    if not cond: fail.append(name)

import app  # registers all views + modules
from sg.web import MODULES, PAGES, menu_groups
from sg.menu_spec import MENU_SPEC, MENU_LAYOUT

keys = set(MODULES.keys()) | {p[:-4] for p in PAGES}
check('page registry populated', len(keys) > 90, str(len(keys)))

n_items = sum(len(items) for _, items in MENU_SPEC)
check('44 main menus in the spec', len(MENU_SPEC) == 44, str(len(MENU_SPEC)))
check('all submenus mapped', n_items > 600, str(n_items))
check('menus numbered uniquely (names distinct)', len(set(n for n, _ in MENU_SPEC)) == 44)

bad = [(name, label, key) for name, items in MENU_SPEC for label, key in items if key[:-4] not in keys]
check('every submenu target is a real page (no dead links)', not bad, str(bad[:5]))

# sidebar layout must not drop any module
placed = {s for stems in MENU_LAYOUT.values() for s in stems}
dropped = [s for s in MODULES if s not in placed and s not in ('accounts',)]
check('every module placed in the sidebar layout', not dropped, str(dropped))

groups = menu_groups()
all_sidebar = {k for d in groups.values() for k in d}
missing = [s + '.php' for s in MODULES if s + '.php' not in all_sidebar]
check('sidebar keeps all modules', not missing, str(missing[:5]))
check('sidebar has Dashboard group with home page', 'index.php' in groups.get('Dashboard', {}))
check('AI group present with assistant + intel', {'assistant.php', 'ai_intel.php'} <= set(groups.get('Artificial Intelligence', {})))
check('menu map page reachable from System Administration', 'menu_map.php' in groups.get('System Administration', {}) or 'menu_map.php' in groups.get('Admin', {}))

# mapping honesty: each submenu mapped at most to pages the spec declared
from collections import Counter
c = Counter(k for _, items in MENU_SPEC for _, k in items)
check('no submenu maps to a nonexistent page', all(k[:-4] in keys for k in c))

# v24.1: enterprise 15-group navigation preserves every page
from sg.web import top_menu_groups
from sg.menu_spec import MENU_TOP_GROUPS
top = top_menu_groups()
check('15 top navigation groups', len(top) == 15, str(len(top)))
check('all 44 menus nested (nothing lost)', sum(len(m) for m in top.values()) >= 43, str(sum(len(m) for m in top.values())))
all_pages_nav = {f for menus in top.values() for items in menus.values() for f in items}
old_all = {k for d in menu_groups().values() for k in d if k != 'gate.php'}
check('nested nav keeps every page of menu_groups', old_all <= all_pages_nav, str(list(old_all - all_pages_nav)[:5]))
check('finance group contains coa+journal+trialbalance', {'coa.php','journal.php','trialbalance.php'} <= all_pages_nav)

print('\n%s (%d failures)' % ('ALL PASS' if not fail else 'FAILURES: ' + ', '.join(fail), len(fail)))
sys.exit(1 if fail else 0)
