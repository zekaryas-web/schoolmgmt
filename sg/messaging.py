"""SMS (AfroMessage, Africa's Talking, Twilio), email (SMTP) and the retry queue."""
import base64, os, random, smtplib, socket, ssl, time, threading
from datetime import datetime
from email.message import EmailMessage
from email.utils import formatdate, make_msgid, formataddr
import requests

from . import cfg as C, db
from .cfg import cfg
from .phpcompat import normalize_phone, valid_email, now_s


class SendError(RuntimeError):
    pass


def log_message(line):
    os.makedirs(C.STORAGE, exist_ok=True)
    with open(os.path.join(C.STORAGE, 'messages.log'), 'a', encoding='utf-8') as f:
        f.write(datetime.now().astimezone().isoformat(timespec='seconds') + ' ' + line + '\n')


def http_post(url, fields, headers=None, auth=None, as_json=False):
    headers = dict(headers or {})
    kw = {'timeout': 10, 'headers': headers, 'verify': C.ca_bundle() or True}
    if as_json: kw['json'] = fields
    else: kw['data'] = fields
    if auth: kw['auth'] = auth
    try:
        r = requests.post(url, **kw)
    except requests.exceptions.SSLError as e:
        raise SendError('Network error: %s. This server has no trusted CA certificate list. Put a cacert.pem file in the storage folder (see README).' % e)
    except requests.exceptions.RequestException as e:
        raise SendError('Network error: %s' % e)
    if r.status_code >= 300:
        raise SendError('Provider returned HTTP %d: %s' % (r.status_code, r.text[:150]))
    return r.text


def send_sms(to, text):
    c = cfg('sms'); to = normalize_phone(to)
    if to == '':
        raise SendError('No phone number')
    need = {'afromessage': 'afromessage_token', 'africastalking': 'at_api_key', 'twilio': 'twilio_token'}
    prov = c['provider']
    if prov in need and not str(c.get(need[prov], '')).strip():
        raise SendError('SMS provider "%s" is selected but its key is empty in config.py' % prov)
    if prov == 'afromessage':
        f = {'to': to, 'message': text}
        if c['afromessage_sender']: f['sender'] = c['afromessage_sender']
        if c['afromessage_identifier']: f['from'] = c['afromessage_identifier']
        r = http_post('https://api.afromessage.com/api/send', f, {'Authorization': 'Bearer ' + c['afromessage_token']}, as_json=True)
        try:
            import json
            j = json.loads(r)
        except ValueError:
            j = None
        if isinstance(j, dict) and 'acknowledge' in j and j['acknowledge'] != 'success':
            errs = (j.get('response') or {}).get('errors') if isinstance(j.get('response'), dict) else None
            if isinstance(errs, list):
                import json
                msg = ' '.join(x if isinstance(x, str) else json.dumps(x) for x in errs)
            else:
                msg = r[:300]
            raise SendError('AfroMessage: ' + msg)
    elif prov == 'africastalking':
        f = {'username': c['at_username'], 'to': to, 'message': text}
        if c['at_sender']: f['from'] = c['at_sender']
        http_post('https://api.africastalking.com/version1/messaging', f, {'apiKey': c['at_api_key'], 'Accept': 'application/json'})
    elif prov == 'twilio':
        http_post('https://api.twilio.com/2010-04-01/Accounts/%s/Messages.json' % c['twilio_sid'],
                  {'To': to, 'From': c['twilio_from'], 'Body': text}, auth=(c['twilio_sid'], c['twilio_token']))
    else:
        log_message('SMS %s: %s' % (to, text))


# ---------- email ----------
def _smtp_connect(host, port, secure):
    """Open the connection, up to 3 tries. IPv4 only: on some networks the IPv6 route to Gmail hangs."""
    why = 'timed out'
    ctx = ssl.create_default_context(cafile=C.ca_bundle()) if C.ca_bundle() else ssl.create_default_context()
    for attempt in range(3):
        if attempt:
            time.sleep(2)
        try:
            ips = [i[4][0] for i in socket.getaddrinfo(host, port, socket.AF_INET, socket.SOCK_STREAM)] or [host]
        except OSError:
            ips = [host]
        addr = ips[attempt % len(ips)]
        try:
            if secure == 'ssl':
                s = smtplib.SMTP_SSL(timeout=10, context=ctx, local_hostname=_me())
                s._host = host           # certificate is checked against the host name
                s.connect(addr, port)
            else:
                s = smtplib.SMTP(timeout=10, local_hostname=_me())
                s._host = host
                s.connect(addr, port)
            return s, ctx
        except (OSError, smtplib.SMTPException) as e:
            why = str(e) or 'timed out'
    raise SendError('Cannot connect to %s:%s after 3 tries (%s). The connection to the mail server is being blocked or dropped by the internet provider, '
                    'firewall or antivirus. Try another network, then press Retry on the Messages page.' % (host, port, why))


def _me():
    n = ''.join(ch for ch in socket.gethostname() if ch.isalnum() or ch in '.-')
    return n or 'localhost'


def smtp_send(c, to, subject, body, photo=None):
    if not str(c['smtp_host']).strip():
        raise SendError('SMTP host is empty in config.py')
    secure = c['smtp_secure']; port = int(c['smtp_port'])
    if port == 465: secure = 'ssl'
    elif port == 587 and secure == 'ssl': secure = 'tls'
    s, ctx = _smtp_connect(c['smtp_host'], port, secure)
    step = 'connect'
    try:
        step = 'EHLO'; s.ehlo()
        if secure == 'tls':
            step = 'STARTTLS'; s.starttls(context=ctx); s.ehlo()
        if c['smtp_user']:
            step = 'sign-in'; s.login(c['smtp_user'], c['smtp_pass'])
        frm = c['from'].replace('\r', '').replace('\n', '').replace('<', '').replace('>', '')
        to = to.replace('\r', '').replace('\n', '').replace('<', '').replace('>', '')
        m = EmailMessage()
        m['Date'] = formatdate(localtime=True)
        m['From'] = formataddr((c['from_name'], frm))
        m['To'] = '<%s>' % to
        m['Subject'] = subject.replace('\r', ' ').replace('\n', ' ')
        m['Message-ID'] = make_msgid(domain=(frm.rsplit('@', 1)[-1] or 'localhost'))
        m.set_content(body, charset='utf-8')
        if photo and os.path.isfile(photo):
            with open(photo, 'rb') as f:
                m.add_attachment(f.read(), maintype='image', subtype='jpeg', filename='gate-photo.jpg')
        step = 'MAIL/RCPT/DATA'; s.send_message(m, from_addr=frm, to_addrs=[to])
        try: s.quit()
        except Exception: pass
    except smtplib.SMTPAuthenticationError as e:
        raise SendError('SMTP error at sign-in (code %s): %s' % (e.smtp_code, (e.smtp_error or b'').decode(errors='replace')[:150]))
    except smtplib.SMTPServerDisconnected:
        raise SendError('SMTP error at %s (code 0): The server sent no reply: the connection was closed or timed out. An antivirus mail shield, firewall or proxy may be blocking it. Run the Network test, or try port 465 with SSL.' % step)
    except ssl.SSLError as e:
        raise SendError('TLS handshake with the mail server failed (%s). If this server has no CA list, add storage/cacert.pem (see README).' % e)
    except smtplib.SMTPResponseException as e:
        raise SendError('SMTP error at %s (code %s): %s' % (step, e.smtp_code, (e.smtp_error or b'').decode(errors='replace')[:150]))
    except (smtplib.SMTPException, OSError) as e:
        raise SendError('SMTP error at %s: %s' % (step, str(e)[:150]))
    finally:
        try: s.close()
        except Exception: pass


def send_email(to, text, subject=None, photo=None):
    c = cfg('email'); subject = subject or (cfg('school_name') + ' attendance')
    if not valid_email(to):
        raise SendError('Invalid email address')
    if c['mode'] == 'smtp':
        smtp_send(c, to, subject, text, photo)
    elif c['mode'] == 'mail':
        import subprocess
        m = EmailMessage(); m['From'] = formataddr((c['from_name'], c['from'])); m['To'] = to; m['Subject'] = subject; m.set_content(text, charset='utf-8')
        try:
            subprocess.run(['/usr/sbin/sendmail', '-t', '-i'], input=m.as_bytes(), check=True, timeout=20)
        except Exception:
            raise SendError('Local sendmail failed on this server. Use mode smtp instead.')
    else:
        log_message('EMAIL %s: %s' % (to, text))


# ---------- diagnostics for the Settings page ----------
def net_diag(host, port):
    rows = []
    try:
        ip = socket.gethostbyname(host)
    except OSError:
        return [['Look up %s' % host, False, 'Cannot resolve the name. Check the internet connection or DNS.']]
    rows.append(['Look up %s' % host, True, ip])
    seen = []
    for p in (port, 587, 465):
        if p in seen: continue
        seen.append(p)
        t = time.time()
        try:
            sk = socket.create_connection((ip, p), timeout=6)
            if p == 465:
                ctx = ssl.create_default_context(cafile=C.ca_bundle()) if C.ca_bundle() else ssl.create_default_context()
                sk = ctx.wrap_socket(sk, server_hostname=host)
            sk.settimeout(6)
            line = sk.recv(515).decode(errors='replace').strip()
            sk.close()
        except (OSError, ssl.SSLError) as e:
            rows.append(['Port %d connect' % p, False, 'No answer: %s. Blocked by a firewall, antivirus or provider?' % (e or 'timed out')]); continue
        secs = round(time.time() - t, 1)
        if line.startswith('220'):
            rows.append(['Port %d mail greeting' % p, True, 'Server answered: %s (%s s)' % (line[:60], secs)])
        else:
            rows.append(['Port %d mail greeting' % p, False, 'Connected, but no mail greeting arrived. Something on this computer or network (antivirus mail shield, firewall, proxy) is probably intercepting email traffic.'])
    return rows


def https_diag(url):
    try:
        r = requests.head(url, timeout=8, verify=C.ca_bundle() or True)
        return [url + ' (secure connection)', True, 'OK (HTTP %d)' % r.status_code]
    except requests.exceptions.RequestException as e:
        return [url + ' (secure connection)', False, str(e)[:200]]


# ---------- the retry queue ----------
def send_pending(attendance_id=None, limit=50):
    mx = int(cfg('max_attempts') or 5)
    sql = "SELECT * FROM notifications WHERE status='pending' AND attempts<?" + (' AND attendance_id=?' if attendance_id else '') + ' ORDER BY id LIMIT %d' % int(limit)
    rows = db.q(sql, [mx, attendance_id] if attendance_id else [mx])
    sent = 0
    for n in rows:
        try:
            if n['channel'] == 'sms':
                send_sms(n['destination'], n['message'])
            else:
                send_email(n['destination'], n['message'], None, os.path.join(C.STORAGE, 'snaps', '%d.jpg' % int(n['attendance_id'])))
            db.ex("UPDATE notifications SET status='sent',attempts=attempts+1,sent_at=?,error=NULL WHERE id=?", [now_s(), n['id']])
            sent += 1
        except Exception as ex:
            failed = n['attempts'] + 1 >= mx
            db.ex('UPDATE notifications SET attempts=attempts+1,status=?,error=? WHERE id=?', ['failed' if failed else 'pending', str(ex)[:250], n['id']])
    return sent


def send_pending_background(attendance_id):
    """Answer the gate first, then send the SMS and email from a background thread."""
    def run():
        try:
            send_pending(attendance_id)
        except Exception:
            pass
        finally:
            db.close()
    threading.Thread(target=run, daemon=True).start()


def notify_guardians(student_id, text, subject=None):
    """Sends one text to a student's guardians by their chosen channel. Returns (sent count, error list)."""
    sent = 0; errs = []
    for g in db.q('SELECT * FROM guardians WHERE student_id=?', [student_id]):
        for ch, to in (('sms', g['phone']), ('email', g['email'])):
            if not to or g['channel'] not in (ch, 'both'):
                continue
            try:
                send_sms(to, text) if ch == 'sms' else send_email(to, text, subject)
                sent += 1
            except Exception as x:
                errs.append('%s: %s' % (ch, x))
    return sent, errs
