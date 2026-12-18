# Due dates, the late list and reminders

## What is late
- **An 8D** is late when the customer's due date has passed and the 8D isn't approved.
- **An action** is late when its due date has passed and it isn't done.
- Due today is not late. The date is read on the plant's own calendar.

## Endpoints
| Call | Who | What it does |
|---|---|---|
| `GET /ncrs/late` | anyone who can view NCRs | Late 8Ds and actions in the person's plants, most days late first |
| `PUT /ncrs/{id}/due` `{"due_on": "2026-12-20"}` or `null` | people who can raise, investigate or approve | Sets or clears the date, until the NCR is closed |
| `PUT /ncrs/{id}/actions/{action_id}/email` `{"email": "…"}` or `null` | the same | Who is reminded; `null` stops the reminders |

`due_on` is also a field of `POST /ncrs` and `PUT /ncrs/{id}`, and `owner_email` of a new action. Like every field of `PUT /ncrs/{id}`, leaving `due_on` out clears it.

## Reminder emails
Run once a day, in the morning: `make reminders w=<workspace>`.

- The owner gets one email the first day an action is late, then one every 7 days until it is done. A new due date starts again.
- Running it twice sends nothing twice. An email the server refused is tried again on the next run, and the command ends with an error code.
- The email holds the action, its due date, the NCR number and a link. It never names the customer, the part or the cause, because an owner can be a supplier.
- An action without an email address gets no reminder; it still shows in the late list.

| Setting | Value |
|---|---|
| `SMTP_URL` | empty: off, nothing is sent or marked as sent. `log`: writes the subject to the log and marks it as sent, for testing only. `smtp://user:password@host:587`: sends. Write `@` and `/` inside the user or password as `%40` and `%2F` |
| `EMAIL_FROM` | the sender; the mail provider must allow this address |
| `APP_URL` | where the link in the email points, e.g. `https://www.ruveqalabs.com` |

Nothing schedules the command yet. If a whole day is missed, the next run sends what is due.
