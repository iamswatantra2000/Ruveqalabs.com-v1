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
`field`: serial, part_no, location, time, clock, machine, line, operator, tool, lot, supplier, result,
defect, measurement, check_point, remarks, ignore. Only measurement, lot and ignore may repeat.
A measurement needs a `name` (60 characters) and may have a `unit` (20).
Errors: 422 `columns_unclear` (no serial, no time, a field used twice, a lot file), 422 `not_asked`.

## `PATCH /imports/{id}/layout`
`{ name }` renames the saved layout. Returns the import.

## Rules
- A layout fits a file when the two cover each other best, and the file has its serial and time columns.
- A result word other than the ones we know is an error. A measurement that isn't a number is left out with a warning.
- The machine is stored as the station. A part is counted in its latest location only.
