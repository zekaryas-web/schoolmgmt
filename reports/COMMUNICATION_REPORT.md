# Batch C — Communication & Support (v24)

Pages: `sg/views/comm.py` · templates: ticket_board/outbox · schema:
`schema_v24.sql` (tickets.priority, tickets.due_at, tickets.first_reply_at,
tickets.resolved_at).

## Helpdesk queue & SLA (`ticket_board.php`)

Complements the existing Helpdesk page (where tickets are logged and
replied):

* **Priorities** with published response limits: High 4 h, Normal 24 h,
  Low 72 h. Setting a priority computes the due time from when the ticket
  was created.
* **Aging and escalation**: open tickets show their age in hours and an
  **overdue** flag once the SLA passes; the header counts open and overdue
  tickets so escalation is visible at a glance.
* First-reply time is now recorded automatically by the reply action (the
  generic status/note handler stamps `first_reply_at` the first time a note
  is saved on a ticket), so "answered" status on the board is real.
* Lifecycle actions: Start (Open → In progress), Resolve (stamps
  `resolved_at`), Reopen (clears it). CSV export.

## Delivery report (`outbox.php`)

The outgoing SMS/email queue (attendance alerts, reminders, parent messages)
finally has a visibility page:

* Counts per channel × status (pending / sent / failed).
* Recent 60 messages with destination, content preview, attempt count and
  the stored error text — so "why did the parent not get the SMS" has a real
  answer.
* Admin actions: retry failed messages (up to 3 total attempts) and purge
  sent messages older than 30 days.

## Honest limits

* Surveys/polls already existed (`polls.php` handles both kinds) and were
  not duplicated; forum, announcements and report cards likewise keep their
  existing pages.
* WhatsApp/Email/SMS *sending* still depends on the configured providers;
  the delivery report shows what actually happened, it cannot make a failed
  send succeed.
