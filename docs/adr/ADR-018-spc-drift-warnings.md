# ADR-018: Drift warnings come from two published rules in our code, checked after every load, with email

- Status: Proposed (Swatantra chose the application and email-first on 20 Dec 2026, D-012; built, not live)
- Date: 21 Dec 2026
- Plan: `docs/plans/spc-drift.md`. Walkthrough: `docs/plans/spc-drift-walkthrough.md`.

## Context
Quality engineers find out about a drifting process when parts fail, too late. The plant files we
already load hold every measurement with its limits, tool changes and times. Swatantra chose drift
warnings as the next application (D-012) and asked for email from the first version, because email
is the easiest way to reach a quality engineer.

## Options
1. **AI reads the measurements and decides.** Flexible, but it can't be checked or repeated, and
   it costs money on every load.
2. **Many Western Electric rules.** Well known, but "8 in a row on one side" fired most on the quiet
   demo week; too many alarms and people stop reading.
3. **Two published rules in plain code.** Averages of 25 parts; a jump test (two averages in a row
   far from normal) and an EWMA creep test (weight 0.2), each 4 standard deviations, and the shift
   must matter next to the spread of single parts.
4. **A background worker on a schedule.** Steady, but one more program to run while the backend is
   on one computer.

## Decision
Option 3, run right after each load (not option 4).
- Rules: `backend/app/modules/analytics/spc.py`, pure calculation. Normal is learned from the first
  40 averages (1,000 parts) after a start; a tool change starts a new normal, but its first parts
  are compared with the old one so a jump is still caught.
- The load saves "check needed" in the same transaction, so a restart can't lose a check; it is
  picked up at the next load or when someone opens the drift page.
- Module `drift` owns tables `drift_checks`, `drift_warnings`, `drift_emails`, `drift_email_off`
  (migration 0020), each with `tenant_id`, forced RLS and a policy. It reads plant data only through
  `mesdata.service`.
- One warning per drift; a later file updates it. People who may act on SPC mark it checked with a
  reason or raise an NCR; the NCR's suspect range starts when the drift began.
- One email per upload per person, only for new warnings, with no part numbers, customers or
  operators. `SMTP_URL=log` until a mail account exists.

## Reason
The same data always gives the same warning, every warning can be explained on its chart, and a
load costs nothing extra. On the demo plant the creep was flagged 9 to 12 hours after it began and
57 hours before the first part outside the limit, and the quiet days gave no warning.

## Consequences
- Warnings are only as new as the last upload; the screen says how new the data is and never says live.
- With no worker, a very large plant may make uploads slow; a worker comes when checks get slow.
- Real emails need Swatantra's mail account, sender address and DNS records at Hostinger.
- Cp/Cpk and "what is drifting?" in the Quality agent are the next steps, not part of this version.
- Elena's gate must still pass before any real plant data.
