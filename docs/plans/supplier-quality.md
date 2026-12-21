# Supplier quality, first version: plan

21 Dec 2026 · **Status (21 Dec): decided by the Architects team on Swatantra's ask. Tasks 1, 2, 3 and 5 built on `feat/any-plant` (answer key, NCR cause, counts, CSV; migration 0021). Task 4, the screens, built after Swatantra approved the Figma screens on 21 Dec (list, one supplier, choose on the NCR, card on Find cause, empty, loading, error); checked in the browser in light and dark. Not live.**
Owners: Kiran (scope), Vikram (design), Elena (safety), Nikhil (AI: none in this version), Tanvi and Ingrid (answer key), Developers (build).
Fourth application in Quality Intelligence, after NCRs and 8D, Traceability Q&A and Drift warnings (D-014).

## Goal

Show the quality engineer, for each supplier, **how many of our problems came from their material**, with every number traceable to parts and NCRs.

**Example, on the demo plant:** week 50 of the NCR pack has clinch-nut lot CL-3129 from SUP-N02 with undersize threads (8 Dec 14:20 to 10 Dec 11:05). The engineer marks that NCR's cause as "supplier, SUP-N02". SUP-N02's row then shows that NCR, the parts it covers, and its PPM against all parts built with SUP-N02 material.

## Done when

1. On the demo data, every supplier's numbers match an answer key written from the planted facts (`database/seeds/ncr_pack/`, `demo_brk220/scenario.toml`), not from the app's output.
2. A supplier is counted against an NCR **only** when an engineer marked it as the cause. The app may suggest suppliers from the lots in the NCR's parts, but never decides blame.
3. Each PPM shows how it was made (parts in supplier-cause NCRs ÷ parts built with that supplier's lots × 1,000,000) and opens the list of those parts.
4. Parts are counted once, with the same rule the 8D uses, even when the same week was loaded twice (learning of 19 Dec).
5. A supplier with no lots in the period says "no material used", not 0 PPM.
6. Nobody sees another company's or plant's suppliers (the RLS tests in `backend/tests/rls` pass for every new table).
7. A download is recorded in the audit trail.
8. Kavya completes a walkthrough in the browser without help.

## What it covers

| Covered | Not covered (and why) |
|---|---|
| Suppliers found in the plant file (material lots and their supplier codes) | Supplier logins or a supplier portal: needs its own security design from Elena |
| Marking an NCR's cause as a supplier, with a suggestion from the lots involved | Sending an 8D request to a supplier and timing their reply: needs that request flow first (version 2) |
| Per supplier and period: lots used, parts built, supplier-cause NCRs (open, closed, days to close), PPM | Incoming inspection PPM: we have no receiving data yet |
| A list of suppliers, one row each, and a detail page | Supplier ranking emails: Drift warnings already sends email; one new email at a time |
| CSV download | AI answers about suppliers: no eval cases for them yet (Nikhil, Aditi) |

The catalog line "8D response time for every supplier" becomes "days to close supplier NCRs" in this version; true response time comes with version 2.

## How it works

1. Plant files load as today. `material_consumption` already holds lot, supplier code and the serial each lot went into.
2. On an NCR, the engineer opens **Cause** and picks "Supplier". The app lists the supplier codes found in the lots of the NCR's parts; the engineer picks one or types another.
3. **Our code** (no AI) counts, per supplier and period: lots used, distinct parts built with their lots, supplier-cause NCRs, and the distinct parts in those NCRs.
4. The supplier list shows one row per supplier, worst PPM first. A row opens the NCRs and the parts behind the number.

## Build order

| # | Task | Owner | Done when |
|---|---|---|---|
| 1 | **Answer key:** expected numbers per supplier on the demo data, including SUP-N02 / CL-3129 and a supplier with no problems | Tanvi, Ingrid | A small script prints the expected table |
| 2 | **Cause on the NCR:** `supplier_code` (and `cause_kind`) on the NCR, set by the 8D investigators and supplier quality engineers; migration with the column only (the table already has tenant_id and forced RLS) | Aman, Sara | API test: set, change and clear; supplier suggestions come from the NCR's own lots |
| 3 | **Counts:** a `supplier_quality` service that reads plant data and NCRs through their services, never their repositories | Aman | "Done when" 1, 3, 4 and 5 pass against the answer key |
| 4 | **Screens:** supplier list and detail, Signal tokens only, light default | Naina, Ravi | Matches the Designers team's screen; `make web-check` passes |
| 5 | **Download:** CSV of the list, audited | Aman | "Done when" 7 |
| 6 | Kavya's walkthrough, docs page `supplier-quality.mdx`, ADR-019 | Kavya, Tara, Vikram | "Done when" 8 |

## Who can do what

Uses the existing `SUPPLIER_COMPLAINTS` action in `backend/app/core/permissions.py`:
- **See the supplier pages:** anyone with view or do on it (quality engineer, quality head, plant head, supplier quality engineer, auditor).
- **Mark an NCR's cause as a supplier:** the people who decide causes in the 8D (`INVESTIGATE_8D`: quality engineers, quality heads) plus supplier quality engineers (`SUPPLIER_COMPLAINTS`). Not everyone who can raise an NCR: every role but auditor can, and blame needs the investigator (Aman, 21 Dec).

## Elena's conditions

- Supplier codes only, as they arrive in the file; no supplier contact details are stored in this version.
- Every change to an NCR's cause is in the audit trail (who, when, old and new value).
- No email in this version.

## Risks

| Risk | What we do |
|---|---|
| **Blaming the wrong supplier.** A part has lots from several suppliers | The app only suggests; a person decides, and the decision is audited |
| **Counting parts twice** (the week-47 double load) | Reuse the 8D's rule for distinct parts; "Done when" 4 |
| **PPM from a tiny volume looks alarming** | Show the parts built next to every PPM |

## Not in this version

Supplier portal, supplier 8D requests and reply times, incoming inspection, emails, AI answers. Each needs a decision of its own after this version is used.
