# Brief · 8D with no plant data (17 Dec 2026)

Step 3 of `docs/plans/8d-any-plant.md`; data design in ADR-014. Maya with Priya, Ingrid and Kiran.

## Job
A quality engineer has a complaint, a label with a lot number and what they know from the floor, but
no MES export. They need a contained, closed 8D that a customer will accept.

## Done
Every step from complaint to report can be finished with typed facts, each one is marked
"Entered by hand", and nothing pretends to be plant data. Drawn in light and dark, and built only
after Swatantra approves.

## Flow
| Step | What changes without data |
|---|---|
| Plant data | Two choices: add the export, or carry on without it. Never a dead end |
| Affected parts | Pick lots or serials, then type each one. Lots also take the pieces returned |
| Contain | List what could be affected, how many pieces and where they are. The returned lots are already filled in |
| Find cause | Three short questions replace the ranking: what changed, was it the cause, why it wasn't caught |
| Write, Approve, Act and close | No change |
| Report | Each typed fact carries "Entered by hand" |

## Rules
- No scores, ranking or "found" ticks on typed facts: there is nothing to compare with.
- Where pieces are is one of three: in stock, at the customer, scrapped. In stock makes a sorting
  task, at the customer makes a customer task, scrapped needs nothing.
- An export added before containment checks the typed numbers. After it, the blocked range stays fixed.

## Example used on every screen (made up, same as ADR-014)
Part HSG-40, customer OEM-B. 14 pieces came back from lot M-105. The tool on machine IM-1 was changed
on 1 Dec at 14:00, T1 to T2, in the middle of lot M-103. Blocked: M-103 and M-105, 10,000 pieces:
7,000 in the warehouse, 3,000 at OEM-B.

## Swatantra's direction (17 Dec)
Seamless, focused, easy: less content, one task per screen, only what is required.
