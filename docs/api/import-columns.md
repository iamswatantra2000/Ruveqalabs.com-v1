# API: matching the columns of a plant's own file

Step 5 of `docs/plans/8d-any-plant.md`. Code: `backend/app/modules/ingestion/{layouts,matched}.py`.
Only a person who may upload plant data can call these; everyone else who sees the plant can read.

## Flow
1. `POST /imports` takes `.xlsx` or CSV (comma, semicolon, tab or `|`). Our own template loads as before and `match` is null.
2. Any other file is compared with the plant's saved layouts. All columns known → `ready` or `has_errors`. Otherwise → `needs_match`.
3. `POST /imports/{id}/columns` answers. The layout is saved at once, and the file is checked through it.
4. Until a file of the layout has loaded (`match.confirmed`), the screen reads one row back first.
5. `POST /imports/{id}/load` as before. Loading a `needs_match` file is refused (`import_needs_match`).

## `match` on `GET /imports/{id}`
```
{ layout_id, layout_name, confirmed, answered,
  sheets:  [{ name, rows, skip,
              columns: [{ key, header, samples[], distinct, clock, field, name, unit, asked }] }],
  preview: [{ sheet, rows: [{ kind: "first" | "failed", row, facts: [{ label, value | at }] }] }],
  parts }
```
`asked`: needs a person. `clock`: holds only a time of day, so "Time of day" is offered.

## `POST /imports/{id}/columns`
```
{ sheets: [{ name, skip, columns: [{ key, field, name?, unit? }] }] }
```
Every sheet of the file must be there; `columns` may be empty when `skip` is true.
`field`: serial, made_lot, qty, part_no, location, time, time_start, clock, station, machine, line,
operator, tool, tool_out, tool_in, lot, supplier, result, defect, qty_checked, qty_failed, measurement,
check_point, remarks, ignore. Only measurement, lot and ignore may repeat.
A measurement needs a `name` (60 characters) and may have a `unit` (20).
Errors: 422 `columns_unclear` (no serial or lot, no time, a lot without pieces, a field
used twice), 422 `lot_as_serial` (a lot number matched as a serial), 422 `not_asked`.

Each row is one part (`serial`), one lot (`made_lot` with `qty`) or one tool change (`tool_in` with a time
and a machine or station). `match` counts them apart: `parts`, `lots` with `pieces`, and `changes`.

## `PATCH /imports/{id}/layout`
`{ name }` renames the saved layout. Returns the import.

## Rules
- A layout fits a file when the two cover each other best, and the file has its serial and time columns.
- A result word other than the ones we know is an error. A measurement that isn't a number is left out with a warning.
- With no `station`, the machine is the station too. A part is counted in its latest location only.
- A lot's rows are added up. If the sheet names stations, only the last one's rows count.
- If two exports hold the same lot, the newest counts. A lower number of pieces is a warning (`lot_drops`).
