# ADR-022: An approval is a signed permit, checked by the connector

- Status: Proposed (Rlabs Studio, task 0.6)
- Date: 22 Dec 2026
- By: Elena, Vikram
- Extends: D-008, D-027

## Context
A senior person must approve before pre-prod and again before production. If that rule lives only on a
screen or in one API check, a bug, a stolen session or a tricked AI could pass it.

## Options
1. **Check the right in the API.** Simple; one mistake there and a change goes live.
2. **Sign a permit after the approval; the connector checks it before it acts.** Two places must fail.
3. **The approver signs with their own device (passkey).** Strongest: even our server can't make a permit.
   Needs passkeys, which come with MFA.

## Decision
Option 2 now, on Demo MES. **Option 3 before any real plant.**

A permit holds: company, plant, station, **package fingerprint**, one environment, one action, who
approved, when it runs out (24 hours), and a number that can be used once. It is signed with Ed25519. The
connector holds only the public key.

The connector refuses when: there is no permit · the signature is wrong · the fingerprint, environment or
action differs · it ran out · its number was used before.

Studio refuses to make a permit when: the approver wrote or edited the change · they lack the right for
that environment · the tests didn't pass for exactly this fingerprint · for production, this fingerprint
didn't run in pre-prod.

- A production approval also makes a permit to go back to the version it replaces. That one lasts while the
  new version is being watched.
- Approvals are only added, never changed, and stand in the audit trail with the reason given.
- The AI has no way to ask for, make or use a permit.

## Reason
The rule is enforced at the last point before the MES, by something the screens and the AI can't change.

## Consequences
- With option 2, whoever controls our server can still sign. That is the reason option 3 is required
  before a real plant.
- One changed character means a new approval. That is intended, and people will feel it.
- Emergency changes have no short cut yet. **Open for Swatantra**, with: who approves at each gate, and
  whether safety-related stations need two people.
- Clocks matter: the connector allows 2 minutes of difference.
- The private key needs a home, a change plan and a way to cancel it: a runbook before phase 3 ends.
