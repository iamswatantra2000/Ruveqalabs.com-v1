# ADR-012: Sign-in by a Ruveqalabs-issued Employee ID, no registration

- Status: Proposed (Architects: Vikram, Kiran, Elena; waits on Swatantra)
- Date: 13 Dec 2026
- Replaces the password part of ADR-008 for the web app. PIN on floor tablets and SSO stay as
  ADR-008 plans them.

## Context
Ruveqalabs is sold to an organization, which already holds who its people are. People must not
register, pick passwords or know a workspace address. Swatantra's flow (13 Dec): landing →
sign in with an Employee ID → product dashboard (Quality Intelligence only for now) → Quality
hub with every quality tool → each sub-app. Desktop and tablet only; no phones in factories.

## Options
1. Sign in with the plant badge number (users.employee_id, e.g. QE07) alone. Rejected: badge
   numbers are printed on NCRs, 8Ds and the audit trail and repeat across companies. Anyone who
   reads one becomes that person, which empties the audit trail and the 8D signature.
2. Badge number + password set by the organization. Rejected: it is the "normal flow" with a
   password to forget and reset, which the founder ruled out.
3. **A generated Employee ID that Ruveqalabs issues per person, which is the whole credential.**
   Chosen.
4. SSO against the organization's identity provider. Later: it is the enterprise end state, but
   pilots don't have one wired yet.

## Decision
- Each person gets a **Ruveqalabs Employee ID**: 12 Crockford base32 characters (60 random
  bits), shown as `K7Q4-9XWD-M2HT`. Typing it forgives case, spaces, dashes and O/I/L.
- Stored only as HMAC-SHA256 with a server pepper (`LOGIN_ID_PEPPER`; staging and prod refuse
  to start with the local default), plus the last 4 characters as a hint. It is unique across
  Ruveqalabs, so the ID alone finds the tenant through `auth_tenant_by_login_id()` (SECURITY
  DEFINER, NOLOGIN owner, returns a tenant id only). There is no workspace field.
- A wrong ID gets one message and names nobody, so wrong tries are capped **per IP**: 10 in 15
  minutes, then 429. Suspended or deactivated people and people with no plant are refused.
  Every refusal and every sign-in is in the audit trail.
- Issuing: `scripts/issue_employee_ids.py` gives the organization's people their IDs in bulk
  (CSV for their admin, audit row per ID). `POST /users/{id}/employee-id` (admins, own plants
  only) replaces one; the old ID and all that person's sessions end at once.
- Sessions are unchanged: server-side in Redis, 30 min idle, 12 h hard limit, httpOnly cookie.
- Authorization is unchanged: the fixed role matrix per plant. The portal shows tools by the
  same permissions (`/auth/me`), and the API checks every call again.

## Reason
It is what the founder asked for (no registration, one ID) while keeping the credential
unguessable, so each audit row and 8D signature still means one person.

## Consequences
- The ID is a bearer secret: losing the slip means asking the admin for a new one. Shared
  plant desktops never autofill it (`autocomplete=off`).
- `users.password_hash` and the lockout columns stay but are unused by sign-in.
- Admin screen to issue and replace IDs (S-admin users) is the next slice.
- Production still runs site-only (the app is closed) until the pilot opens it.
