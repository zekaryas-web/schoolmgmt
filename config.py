"""Edit these values for your school and server.
Anything saved later from the Settings page is stored in storage/settings.json and overrides this file.
Database values can also come from environment variables: SG_DB_HOST, SG_DB_NAME, SG_DB_USER, SG_DB_PASS."""
import os

CONFIG = {
    'db': {
        'host': os.environ.get('SG_DB_HOST', '127.0.0.1'),
        'port': int(os.environ.get('SG_DB_PORT', '3306')),
        'name': os.environ.get('SG_DB_NAME', 'school_gate'),
        'user': os.environ.get('SG_DB_USER', 'root'),
        'pass': os.environ.get('SG_DB_PASS', ''),
        'charset': 'utf8mb4',
    },
    'school_name': 'Addis Bright Academy',
    'timezone': 'Africa/Addis_Ababa',
    'currency': 'ETB',                 # shown next to fee amounts
    'debounce_seconds': 10,            # ignore a repeat scan of the same student inside this time
    'device_key': 'CHANGE_ME_TO_A_LONG_RANDOM_STRING',  # for RFID/NFC readers that call /api/scan
    'max_attempts': 5,                 # retries before a message is marked failed
    'ca_bundle': '',                   # optional path to a cacert.pem; storage/cacert.pem is used automatically
    'force_https': False,              # turn on from Settings once https:// works

    'sms': {
        # log = test only (writes to storage/messages.log, sends nothing)
        # afromessage | africastalking | twilio = real SMS
        'provider': 'log',
        'afromessage_token': '', 'afromessage_sender': '', 'afromessage_identifier': '',
        'at_username': '', 'at_api_key': '', 'at_sender': '',
        'twilio_sid': '', 'twilio_token': '', 'twilio_from': '',
    },

    'email': {
        # log = test only | smtp = real email through your mail server (recommended) | mail = local sendmail
        'mode': 'log',
        'from': 'no-reply@example.com', 'from_name': 'School Gate',
        # For mode = smtp. Gmail example: smtp.gmail.com, 587, tls, your address, an App Password
        'smtp_host': 'smtp.gmail.com', 'smtp_port': 587,
        'smtp_secure': 'tls',          # tls (port 587) | ssl (port 465) | none
        'smtp_user': '', 'smtp_pass': '',
    },

    'templates': {
        'in':  '{name} entered {school} at {time} on {date}.',
        'out': '{name} left {school} at {time} on {date}.',
    },
}
