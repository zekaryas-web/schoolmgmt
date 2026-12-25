"""Outgoing webhooks (v18): every gate scan can be pushed to another system —
a billing service, a BI pipeline, Slack, anything that accepts JSON.

Delivery: POST with JSON body and two headers:
  X-SG-Event:    the event name ('scan')
  X-SG-Signature: HMAC-SHA256 of the raw body using the hook's secret,
                  prefixed 'sha256=' — so the receiver can verify authenticity.
Delivery runs in a short-lived background thread and never blocks the gate;
failures only update the status shown on the Devices page.
"""
import hashlib, hmac, json, threading, time
import requests

from . import db
from .cfg import cfg
from .phpcompat import now_s

TIMEOUT = 6


def _deliver(hook_id, url, secret, event, body):
    status = 'error'
    try:
        r = requests.post(url, data=body, timeout=TIMEOUT,
                          headers={'Content-Type': 'application/json', 'X-SG-Event': event,
                                   'X-SG-Signature': 'sha256=' + hmac.new(secret.encode(), body, hashlib.sha256).hexdigest(),
                                   'User-Agent': 'SchoolGate-Webhook/1.0'},
                          verify=cfg('verify_ssl', True) is not False)
        status = 'HTTP %d' % r.status_code
    except Exception as x:
        status = ('error: %s' % x)[:40]
    try:
        db.ex('UPDATE webhooks SET last_status=?, last_at=? WHERE id=?', [status[:40], now_s(), hook_id])
    except Exception:
        pass


def fire(event, payload):
    """Post `payload` to every active webhook of this event. Never raises."""
    try:
        hooks = db.q('SELECT id, url, secret FROM webhooks WHERE active=1 AND event=?', [event])
    except Exception:
        return
    if not hooks:
        return
    body = json.dumps({'event': event, 'at': now_s(), 'data': payload}, default=str).encode()
    for h in hooks:
        threading.Thread(target=_deliver, args=(h['id'], h['url'], h['secret'] or '', event, body), daemon=True).start()
