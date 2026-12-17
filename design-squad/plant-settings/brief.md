# Brief · Plant settings (17 Dec 2026)

Step 4b of `docs/plans/8d-any-plant.md`; data design in ADR-015. Maya with Ingrid, Sara and Naina.

## Job
A plant admin sets up a new plant in a few minutes, without typing lists.

## Done
All six settings can be seen and changed on screen. Only the time zone is required. Names found in a
file are explained once. Drawn in light and dark, and built only after Swatantra approves.

## Flow
| Screen | One task |
|---|---|
| 1 Settings, new plant | See that only the time zone is needed |
| 2 Time zone | Pick it, and check it against the clock on the wall |
| 3 New locations, after an import | Say what each name means |
| 4 New defect codes, after an import | Give each code a name |
| 5 Limits | Add the lowest and highest value for a measurement |
| 6 ID formats | Type one real serial and one real staff ID |
| 7 Settings, plant with data | Everything filled in, time zone locked |

## Rules
- Nothing is preselected: a habit click would put a wrong meaning on the plant's stock.
- "Later" is always allowed. An unexplained location counts as in stock, so it still gets sorted.
- Same example as step 3 (made up): Pune plant, part HSG-40, machine IM-1.
