"""Configuration: config.py defaults, overridden by storage/settings.json (written by the Settings page)."""
import copy, json, os, time, threading

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STORAGE = os.path.join(ROOT, 'storage')
UPLOADS = os.path.join(ROOT, 'uploads')
SETTINGS_FILE = os.path.join(STORAGE, 'settings.json')
_lock = threading.Lock()
_cache = {'mtime': None, 'cfg': None}


def _merge(base, over):
    """Like PHP array_replace_recursive: dicts merge, everything else is replaced."""
    for k, v in over.items():
        if isinstance(v, dict) and isinstance(base.get(k), dict):
            _merge(base[k], v)
        else:
            base[k] = v
    return base


def load():
    from config import CONFIG
    try:
        mtime = os.path.getmtime(SETTINGS_FILE)
    except OSError:
        mtime = None
    with _lock:
        if _cache['cfg'] is not None and _cache['mtime'] == mtime:
            return _cache['cfg']
        c = copy.deepcopy(CONFIG)
        if mtime is not None:
            try:
                with open(SETTINGS_FILE, encoding='utf-8') as f:
                    o = json.load(f)
                if isinstance(o, dict):
                    _merge(c, o)
            except (OSError, ValueError):
                pass
        _cache['cfg'], _cache['mtime'] = c, mtime
        return c


def cfg(key, default=None):
    return load().get(key, default)


def save_settings(patch):
    os.makedirs(STORAGE, exist_ok=True)
    cur = {}
    if os.path.isfile(SETTINGS_FILE):
        try:
            with open(SETTINGS_FILE, encoding='utf-8') as f:
                cur = json.load(f) or {}
        except (OSError, ValueError):
            cur = {}
    new = _merge(cur, patch)
    try:
        tmp = SETTINGS_FILE + '.tmp'
        with open(tmp, 'w', encoding='utf-8') as f:
            json.dump(new, f, indent=2)
        os.replace(tmp, SETTINGS_FILE)
        os.chmod(SETTINGS_FILE, 0o600)
    except OSError:
        raise RuntimeError('Cannot write storage/settings.json. Make the storage folder writable.')
    with _lock:
        _cache['mtime'] = None


def ca_bundle():
    for f in (str(cfg('ca_bundle') or ''), os.path.join(STORAGE, 'cacert.pem')):
        if f and os.path.isfile(f):
            return f
    return None


def device_key_ok():
    k = str(cfg('device_key') or '')
    return len(k) >= 16 and k != 'CHANGE_ME_TO_A_LONG_RANDOM_STRING'


def apply_timezone():
    tz = cfg('timezone') or 'UTC'
    if hasattr(time, 'tzset'):
        os.environ['TZ'] = tz
        time.tzset()
    else:
        os.environ.pop('TZ', None)      # Windows cannot read zone names: use the PC clock
