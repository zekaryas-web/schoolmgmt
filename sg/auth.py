"""Account-security helpers: TOTP two-factor codes and single-use password reset tokens.

Both are standard algorithms implemented with the standard library only, so no new
dependencies: TOTP is RFC 6238 (the same codes Google Authenticator and Authy show),
and reset tokens are random 48-hex-char strings stored only as sha256 hashes.
"""
import base64, hashlib, hmac, secrets, struct, time

from . import db


# ---------------- TOTP (RFC 6238, 6 digits / 30 s) ----------------
def new_totp_secret():
    return base64.b32encode(secrets.token_bytes(20)).decode().rstrip('=')


def _code(secret, counter):
    counter = int(counter)
    pad = '=' * ((8 - len(secret) % 8) % 8)
    key = base64.b32decode(secret.upper() + pad)
    msg = struct.pack('>Q', counter)
    digest = hmac.new(key, msg, hashlib.sha1).digest()
    o = digest[-1] & 0x0F
    n = (struct.unpack('>I', digest[o:o + 4])[0] & 0x7FFFFFFF) % 1000000
    return '%06d' % n


def verify_totp(secret, code, window=1):
    """Accepts the code of the current 30 s step plus one before and one after (clock drift)."""
    code = (code or '').strip().replace(' ', '')
    if not code.isdigit() or not secret:
        return False
    counter = int(time.time()) // 30
    good = hmac.compare_digest(code, _code(secret, counter))
    for off in range(1, window + 1):
        good = good or hmac.compare_digest(code, _code(secret, counter - off))
        good = good or hmac.compare_digest(code, _code(secret, counter + off))
    return good


def otpauth_uri(secret, username, school):
    label = (school or 'School Gate').replace(':', ' ') + ':' + (username or 'user').replace(':', ' ')
    from urllib.parse import quote
    return ('otpauth://totp/' + quote(label) + '?secret=' + secret + '&issuer='
            + quote(school or 'School Gate') + '&digits=6&period=30')


# ---------------- password reset tokens ----------------
RESET_TTL_MINUTES = 30


def _hash(raw):
    return hashlib.sha256(raw.encode()).hexdigest()


def create_reset_token(username):
    """Stores a hashed one-time token valid for 30 minutes; returns the raw token."""
    raw = secrets.token_hex(24)
    db.ex('DELETE FROM password_resets WHERE username=?', [username])   # one active link per user
    db.ex('INSERT INTO password_resets(token_hash, username, expires) VALUES(?,?, DATE_ADD(NOW(), INTERVAL ? MINUTE))',
          [_hash(raw), username, RESET_TTL_MINUTES])
    return raw


def reset_token_user(raw):
    """Returns the username when the token is valid and not expired, otherwise None."""
    if not raw or not str(raw).isalnum() or len(raw) < 40:
        return None
    r = db.q1('SELECT username FROM password_resets WHERE token_hash=? AND expires > NOW()', [_hash(raw)])
    return r['username'] if r else None


def consume_reset_token(raw):
    """Deletes the token (single use). Call after the password was changed."""
    if raw:
        db.ex('DELETE FROM password_resets WHERE token_hash=?', [_hash(raw)])
