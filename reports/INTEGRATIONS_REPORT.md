# Batch D — Third-Party Integrations (v24)

Existing honest connectors (kept, not duplicated): BigBlueButton (signed
checksum API), Zoom (server-to-server OAuth), WhatsApp Cloud API, Moodle
(web service token + CSV exports), email/SMTP and SMS gateway via Settings,
outgoing webhooks + bearer-token REST API (`/api/v2`) via Security.

## New: payment gateway

* Settings (provider, API base URL, secret key) live in the encrypted-at-rest
  settings store and are edited on the **Integrations** page.
* **Test connection** performs a real HTTPS call — `GET {base}/v1/banks` with
  `Authorization: Bearer <secret>` (works with Chapa, the default; any
  provider implementing that endpoint style works with a changed base URL).
  HTTP 200 = passed; anything else shows the provider's actual response so
  the failure can be diagnosed.
* Every test is written to `integration_log` and shown on the page with the
  last result per service.
* The page states clearly: money collection happens on the provider's site or
  app; the school records the received payment on Fees / Store / Canteen
  pages. **No simulated payment flow exists in this system.**

## Still honest refusals

* Google Meet / Microsoft Teams: paste-the-link flow with validation; OAuth
  meeting creation would need a verified per-school cloud app and is
  explicitly not faked.
* Bank integration (statement import / reconciliation) is not implemented
  yet; the accounting core from batch A is the foundation it would sit on.
