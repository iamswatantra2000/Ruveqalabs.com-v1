# ADR-014: Parts, lots, machines and "what changed" in the plant data

- Status: Accepted (approved by Swatantra on 17 Dec 2026). Built in step 6, without `tool_position`
- Date: 17 Dec 2026
- Plan: step 2 of `docs/plans/8d-any-plant.md`; tables changed in migration 0016

## Context
The MES tables assume one number is one part, made on one machine per station. Many plants track
**lots**: one number for 5,000 pieces, made over four hours on one of several machines.

We ran today's tool-run query on a made-up moulding station: two machines, lots of 5,000, a tool
change in the middle of lot M-103, pieces returned from lot M-105, and one lot exported twice.

| | Suspect |
|---|---|
| Today's query | "5 parts", and it includes the other machine's lots |
| This design | lots M-103 and M-105: **10,000 pieces**, 7,000 in the warehouse, 3,000 at the customer |

Also found: the location names `SCRAP` and `CUST` are fixed in code (`ncr/service.py`). A plant that
writes "CUSTOMER" would never be told to warn its customer.

## Options
1. **A `units` table** (every part and lot is a row; facts point to its id). The cleanest model, but
   every import must first find or create units, undoing an import gets harder, and all trace
   queries change. Rejected for now: high cost, and nothing in steps 3 to 8 needs it.
2. **Separate lot tables.** Rejected: every trace, count and cause query would exist twice.
3. **Keep the tables, and add what is missing: kind, quantity, machine and start time.** Chosen.

## Decision

### 1. One number, two kinds
`serial_no` keeps its name and holds a serial **or** a lot number. A new `unit_kind` says which.
Screens say "part" or "lot" to match.

### 2. Column changes

| Table | Add | Meaning |
|---|---|---|
| `production_events` | `unit_kind` (`serial` or `lot`, default `serial`) | what the number identifies |
| | `qty` (whole number, default 1, above 0) | pieces in this row |
| | `ts_start` (optional) | when the lot started; `ts` stays the end |
| `production_events`, `process_parameters`, `quality_results` | `equipment_id` (optional) | which machine, same name as in `equipment_events` |
| | `tool_position` (optional) | cavity, nest or spindle |
| `quality_results` | `qty_checked`, `qty_failed` (optional) | for a lot: "80 checked, 3 failed" |
| `ncr_items` | `unit_kind`, `qty_affected` (optional), `by_hand` (default false) | an affected lot, or a number that isn't in the plant data |

Existing rows become serials with quantity 1, so today's results don't change.

### 3. New table `plant_changes`: the answer to "what changed?"
Plant, optional line, station and machine; kind (tool, material, person, method, machine setting,
measurement, other); when it started and, if known, ended; what it was before and after; a reference.
Each row comes from an import (with its source row) **or** was entered by a person on an NCR. A wrong
entry is withdrawn, never deleted. It gets `tenant_id`, forced RLS and a policy. Recorded tool changes
stay in `equipment_events`; the timeline shows both.

### 4. Rules for tracing
1. **A lot is suspect as a whole** if any of it ran during the suspect time.
2. **Pieces are added up, not rows counted.** A lot's quantity is the sum of its completed rows, so
   one lot can sit in several locations.
3. **If two exports contain the same lot, the newest loaded one counts.** Lots are never added twice.
4. **Tool runs are per machine.** If a station has several machines and a tool change doesn't say
   which one, no tool range is suggested there.
5. **Cause ranking counts lots, not pieces.** 5,000 pieces from one lot are one observation. Below a
   minimum number of lots, the app lists the differences without ranking them. Tanvi's lot plant sets
   that minimum in step 6.
6. **Typed facts never pretend to be plant data.** They are marked "entered by hand" in the app, the
   report and the audit trail, and they don't feed the cause ranking.

### 5. Location meaning is a plant setting
Each plant says what its location names mean: in stock, at the customer, or scrapped. An unknown name
counts as in stock, so it still gets sorted. This is added to step 4.

## When each part is built

| Step | Built then |
|---|---|
| 3 · 8D with no plant data | `ncr_items` columns, `plant_changes` |
| 4 · Plant settings | location meanings |
| 5 · Match your columns | `import_layouts` only. *Changed 17 Dec:* the MES lot, quantity and machine columns move to step 6, the first to use them |
| 6 · Better tracing | the rules in section 4 |

Until step 6, a file that tracks lots is refused with a clear message, so no lot is ever counted as
one part.

## Reason
It handles lot plants without rebuilding what works. Loading, undo and tenant isolation stay as they
are, and every added column has a safe default.

## Consequences
- **The name `serial_no` is no longer exact.** Renaming it touches 14 files and the API for no user
  benefit. If we later need full part-in-part genealogy, option 1 is the way and would replace it.
- **Whole-lot suspicion can block more than needed.** Ingrid accepts this: blocking too much costs
  sorting time, blocking too little ships bad parts.
- **Rule 3 trusts the newest export.** If it holds only part of a lot, the quantity will be too low.
  Step 6 must warn when a lot's quantity drops between exports.

## Not covered
- Parts inside assemblies, more than one level deep.
- One NCR across several lines with plant data. Typed facts may name several lines.
- Continuous or batch processes (food, chemical, pharma).

## Checks before this counts as done
- BRK-220 still gives 1,246 suspect parts and the same top 3 causes.
- The moulding example above becomes a permanent test: M-103 and M-105, 10,000 pieces.
- The tenant isolation suite covers `plant_changes`.
