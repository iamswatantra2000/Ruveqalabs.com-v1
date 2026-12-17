# ADR-015: Plant settings

- Status: Accepted (approved by Swatantra on 17 Dec 2026)
- Date: 17 Dec 2026
- Plan: step 4 of `docs/plans/8d-any-plant.md`. The time zone is built (migration 0013). The other five settings are design only.

## Context
Five facts about the demo plant are still fixed in code. At any other plant they give wrong results:

| Setting | Today | What goes wrong elsewhere |
|---|---|---|
| Location names | only `SCRAP` and `CUST` are known | a plant that writes "CUSTOMER" is never told to warn its customer |
| Staff ID format | `OP`, `QE`, `SV`, `AD`, `QH` + digits | any other ID goes to the AI provider **unmasked** |
| Defect codes | four codes | the plant's own codes can't be used |
| Limits | press force on BRK-220 | no out-of-limit parts are found |
| Serial format | `BRK220-L3-` + 7 digits | every other serial is an error |

## Options
1. **One JSON column on `plants`.** Quick, but limits can run to thousands of rows, and the audit trail
   would show "settings changed", not which limit. Rejected.
2. **Tables for the lists, columns for the single values.** Chosen.

## Decision

### 1. Tables
All three have `tenant_id`, `plant_id`, forced RLS and a policy.

| Table | Holds |
|---|---|
| `defect_codes` | code, name, and the words files use for it ("cracked", "crack") |
| `process_limits` | part, station, parameter, unit, lowest, highest (either can be empty) |
| `stock_locations` | location name, meaning: in stock, at the customer or scrapped |

`plants` gains `serial_example` and `staff_id_example`, both optional. The person types one real
example ("BRK220-L3-0047815") and code works out the pattern: letters stay, digits can vary.

### 2. Only the time zone is required
| If not set | The app |
|---|---|
| Location meaning | counts it as in stock, so it still gets sorted (ADR-014) |
| Staff ID format | masks every staff ID found in the plant's data, and can't know typed ones |
| Defect codes | takes the code as written |
| Limits | shows no out-of-limit count, and says why |
| Serial format | accepts any serial |

### 3. The plant's file fills most of it
After an import, the app lists the defect codes and location names it hasn't seen before. The person
says what each one means, once. Nobody types a list by hand.

### 4. The time zone locks once data is loaded
Stored times were worked out with it. To change it, undo the imports first.

### 5. Who can change settings
Plant admins (the existing `manage_users` permission, which already covers master data). Every change
goes in the audit trail with the old and new value.

## Consequences
- The demo plant's values move from code into rows, so its results must not change.
- An NCR already contained keeps the location meanings it was contained with.
- Step 5 saves column layouts next to these settings.

## Checks before this counts as done
- BRK-220 still gives 1,246 suspect parts and the same top 3 causes.
- A plant that writes "CUSTOMER" gets the "ask the customer to hold" task.
- A staff ID in another format never reaches the AI provider.
- The isolation suite covers the three tables.

## Added while building (17 Dec)

Limits and defect names are applied **when plant data is read**, not written onto the rows. Imported
plant records can only be added or removed (migration 0005), and that rule stays. So a new limit also
judges parts loaded earlier, and a wrong limit is fixed by changing it. An NCR that is already
contained keeps the counts it was contained with.
