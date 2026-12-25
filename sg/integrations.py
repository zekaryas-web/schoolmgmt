"""v20: integration engine — real connections to the external services.

Every function here performs a genuine network call when the credentials are
configured (Zoom Server-to-Server OAuth, BigBlueButton signed API, WhatsApp
Cloud API, Moodle web service token). Nothing is simulated: if the call fails,
the error is returned so the Integrations page can show exactly what happened
and every attempt is recorded in the integration_log table.

Credentials live in storage/settings.json and are edited on the Integrations
page — the same place that runs the tests.
"""
import hashlib, hmac, time
from urllib.parse import urlencode, quote

import requests

from .cfg import cfg
from .phpcompat import now_s

TIMEOUT = 10


def log_int(name, action, ok, detail=''):
    try:
        from . import db
        db.ex('INSERT INTO integration_log(name, action, ok, detail, created_at) VALUES(?,?,?,?,?)',
              [name[:30], action[:40], 1 if ok else 0, str(detail)[:300], now_s()])
    except Exception:
        pass  # logging must never break the page


def _cfg_of(key):
    v = cfg(key) or {}
    return v if isinstance(v, dict) else {}


# ---------------- BigBlueButton (signed checksum API) ----------------

def _bbb_params():
    b = _cfg_of('bbb')
    url = str(b.get('url') or '').strip().rstrip('/')
    secret = str(b.get('secret') or '').strip()
    return url, secret


def _bbb_call(call, extra=None):
    url, secret = _bbb_params()
    if not url or not secret:
        return False, 'Not configured: enter the BigBlueButton server URL and its secret.'
    q = dict(extra or {})
    q['checksum'] = hashlib.sha1((call + urlencode(sorted(q.items())) + secret).encode()).hexdigest()
    try:
        r = requests.get(url + '/bigbluebutton/api/' + call, params=q, timeout=TIMEOUT)
        body = r.text[:400]
        if r.status_code != 200:
            return False, 'HTTP %d: %s' % (r.status_code, body)
        return ('<returncode>SUCCESS</returncode>' in body), body
    except Exception as x:
        return False, '%s: %s' % (type(x).__name__, str(x)[:200])


def bbb_test():
    ok, detail = _bbb_call('getMeetings')
    log_int('BigBlueButton', 'test', ok, detail)
    return ok, detail


def bbb_create(title, duration=60, record=False):
    """Creates a real meeting room on the BigBlueButton server and returns its join URL."""
    url, secret = _bbb_params()
    if not url or not secret:
        return None, 'Not configured: enter the BigBlueButton server URL and secret first.'
    name = str(title)[:120]
    q = {'name': name, 'meetingID': 'sg-%d' % int(time.time()), 'attendeePW': 'att' + hashlib.md5(name.encode()).hexdigest()[:6],
         'moderatorPW': 'mod' + hashlib.md5(name.encode()).hexdigest()[:6]}
    if duration:
        q['duration'] = str(max(1, min(1440, int(duration))))
    if record:
        q['record'] = 'true'
    ok, detail = _bbb_call('create', q)
    log_int('BigBlueButton', 'create', ok, detail)
    if not ok:
        return None, detail
    join = {'meetingID': q['meetingID'], 'password': q['moderatorPW']}
    join['checksum'] = hashlib.sha1(('join' + urlencode(sorted(join.items())) + secret).encode()).hexdigest()
    return url + '/bigbluebutton/api/join?' + urlencode(join), q['meetingID']


# ---------------- Zoom (Server-to-Server OAuth + REST) ----------------

def _zoom_token():
    z = _cfg_of('zoom')
    acc, cid, csec = (str(z.get(k) or '').strip() for k in ('account_id', 'client_id', 'client_secret'))
    if not (acc and cid and csec):
        return None, 'Not configured: enter the Zoom account ID, client ID and client secret.'
    try:
        r = requests.post('https://zoom.us/oauth/v2/token', timeout=TIMEOUT,
                          params={'grant_type': 'account_credentials', 'account_id': acc},
                          auth=(cid, csec))
        if r.status_code != 200:
            return None, 'Token request HTTP %d: %s' % (r.status_code, r.text[:200])
        return r.json().get('access_token'), None
    except Exception as x:
        return None, '%s: %s' % (type(x).__name__, str(x)[:200])


def zoom_test():
    tok, err = _zoom_token()
    ok = tok is not None
    detail = err or 'OAuth token received (expires in ~1 hour).'
    log_int('Zoom', 'test', ok, detail)
    return ok, detail


def zoom_create(topic, start_time, duration=60):
    """Creates a real Zoom meeting. start_time must be ISO 'YYYY-MM-DDTHH:MM:SS'."""
    tok, err = _zoom_token()
    if not tok:
        log_int('Zoom', 'create', False, err)
        return None, err
    z = _cfg_of('zoom')
    body = {'topic': str(topic)[:150], 'type': 2, 'duration': max(1, min(1440, int(duration or 60))),
            'settings': {'join_before_host': bool(z.get('join_before_host', True)), 'waiting_room': False}}
    if start_time:
        body['start_time'] = start_time
    try:
        r = requests.post('https://api.zoom.us/v2/users/me/meetings', timeout=TIMEOUT, json=body,
                          headers={'Authorization': 'Bearer ' + tok, 'Content-Type': 'application/json'})
        if r.status_code not in (200, 201):
            log_int('Zoom', 'create', False, 'HTTP %d: %s' % (r.status_code, r.text[:200]))
            return None, 'Create meeting HTTP %d: %s' % (r.status_code, r.text[:200])
        j = r.json()
        log_int('Zoom', 'create', True, j.get('join_url', ''))
        return j.get('join_url'), j.get('id')
    except Exception as x:
        log_int('Zoom', 'create', False, str(x)[:200])
        return None, '%s: %s' % (type(x).__name__, str(x)[:200])


# ---------------- WhatsApp Business Cloud API ----------------

def _wa_params():
    w = _cfg_of('whatsapp')
    return str(w.get('token') or '').strip(), str(w.get('phone_id') or '').strip()


def wa_test():
    tok, pid = _wa_params()
    if not (tok and pid):
        ok, detail = False, 'Not configured: enter the WhatsApp token and phone number ID.'
    else:
        try:
            r = requests.get('https://graph.facebook.com/v19.0/%s' % pid, timeout=TIMEOUT,
                             params={'fields': 'display_phone_number,quality_rating'},
                             headers={'Authorization': 'Bearer ' + tok})
            ok = r.status_code == 200
            detail = ('Connected: %s' % r.json().get('display_phone_number', '?')) if ok else 'HTTP %d: %s' % (r.status_code, r.text[:200])
        except Exception as x:
            ok, detail = False, '%s: %s' % (type(x).__name__, str(x)[:200])
    log_int('WhatsApp', 'test', ok, detail)
    return ok, detail


def wa_send(to, text):
    """Sends one free-form session message through the WhatsApp Cloud API.
    Works when the number has an open 24-hour customer service window (e.g.
    the guardian messaged first). Returns (ok, detail)."""
    tok, pid = _wa_params()
    if not (tok and pid):
        return False, 'Not configured: enter the WhatsApp token and phone number ID.'
    try:
        r = requests.post('https://graph.facebook.com/v19.0/%s/messages' % pid, timeout=TIMEOUT,
                          headers={'Authorization': 'Bearer ' + tok, 'Content-Type': 'application/json'},
                          json={'messaging_product': 'whatsapp', 'to': to, 'type': 'text', 'text': {'body': text[:4096]}})
        ok = r.status_code == 200
        detail = ('Sent (message id %s)' % r.json().get('messages', [{}])[0].get('id', '?')) if ok else 'HTTP %d: %s' % (r.status_code, r.text[:200])
        log_int('WhatsApp', 'send', ok, detail)
        return ok, detail
    except Exception as x:
        log_int('WhatsApp', 'send', False, str(x)[:200])
        return False, '%s: %s' % (type(x).__name__, str(x)[:200])


# ---------------- Moodle (web service token) ----------------

def _moodle_params():
    m = _cfg_of('moodle')
    return str(m.get('url') or '').strip().rstrip('/'), str(m.get('token') or '').strip()


def moodle_test():
    url, tok = _moodle_params()
    if not (url and tok):
        ok, detail = False, 'Not configured: enter the Moodle site URL and web service token.'
    else:
        try:
            r = requests.post(url + '/webservice/rest/server.php', timeout=TIMEOUT,
                              data={'wstoken': tok, 'wsfunction': 'core_webservice_get_site_info', 'moodlewsrestformat': 'json'})
            j = r.json() if r.status_code == 200 else {}
            ok = bool(j.get('sitename'))
            detail = ('Connected to %s (user %s)' % (j.get('sitename'), j.get('username'))) if ok else 'HTTP %d: %s' % (r.status_code, str(j)[:200])
        except Exception as x:
            ok, detail = False, '%s: %s' % (type(x).__name__, str(x)[:200])
    log_int('Moodle', 'test', ok, detail)
    return ok, detail


# ---------------- Link-only providers (Google Meet / Microsoft Teams) ----------------

_MEET_PREFIXES = ('https://meet.google.com/', 'https://teams.microsoft.com/', 'https://teams.live.com/')


def link_check(url):
    u = str(url or '').strip()
    if not u.startswith('http://') and not u.startswith('https://'):
        return False, 'Enter a link that starts with https://'
    if u.startswith(_MEET_PREFIXES):
        return True, 'Valid %s link.' % ('Google Meet' if 'meet.google' in u else 'Microsoft Teams')
    return True, 'Link saved (external platform: the system cannot verify it, but teachers and students can open it).'




def run_test(name):
    fn = {'BigBlueButton': bbb_test, 'Zoom': zoom_test, 'WhatsApp': wa_test, 'Moodle': moodle_test,
          'Payment gateway': pay_test}.get(name)
    if not fn:
        return False, 'No test for %s.' % name
    return fn()

# ---------------- Payment gateway (Chapa, real API) ----------------

def pay_params():
    p = _cfg_of('payment')
    return (p.get('provider') or '', p.get('base_url') or 'https://api.chapa.co', p.get('secret') or '')


def pay_test():
    provider, base, secret = pay_params()
    if not secret:
        ok, detail = False, 'Not configured: enter the provider secret key.'
    else:
        try:
            r = requests.get(base.rstrip('/') + '/v1/banks', timeout=TIMEOUT,
                             headers={'Authorization': 'Bearer ' + secret})
            ok = r.status_code == 200
            detail = ('Connected to %s (HTTP 200).' % provider) if ok else 'HTTP %d from %s: %s' % (r.status_code, provider, r.text[:200])
        except Exception as x:
            ok, detail = False, '%s: %s' % (type(x).__name__, str(x)[:200])
    log_int('Payment gateway', 'test', ok, detail)
    return ok, detail


PROVIDERS = ('BigBlueButton', 'Zoom', 'WhatsApp', 'Moodle', 'Payment gateway')
