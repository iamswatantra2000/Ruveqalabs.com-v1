# ADR-013: Raise an NCR as a guided flow, with the MES import inside it

- Status: Proposed (Architects: Vikram, Kiran, Elena; waits on Swatantra)
- Date: 13 Dec 2026

## Context
An NCR can't be investigated without the plant's MES data: the affected serials are looked up
in it and the trace runs on it. Until now the person had to leave "Raise an NCR", open Imports,
load the export and come back. Swatantra (13 Dec): the import belongs inside the NCR, and
raising an NCR should be a step-by-step flow the person follows along. Keep it simple.

## Options
1. Keep one long form and add an upload box to it. Rejected: one screen with every decision on
   it (Hick), and the upload competes with the complaint fields.
2. A wizard that always makes the person upload. Rejected: most NCRs are raised on data that is
   already loaded; forcing an upload adds a step and risks loading the same week twice.
3. **A 4-step guided flow where the data step shows how fresh the plant's data is and offers the
   import only when it is needed.** Chosen.

## Decision
- `/ncrs/new` is a workflow tracker with four steps, one on screen at a time:
  1. **Complaint**: customer, complaint reference, defect, plant, what the customer saw.
  2. **Plant data**: the plant's MES data range and a status (Up to date / Older than 2 days /
     Missing). If missing, the import is shown at once and Continue waits for it; otherwise
     "Add a newer export" opens it. The import is the same API as the MES data tool (upload →
     row check → "Add to plant data"); errors show the first fixes and the full CSV inline.
  3. **Affected parts**: serials checked against the plant data as they are typed. Serials not
     in the data block Continue and offer "Add MES data", which reopens step 2.
  4. **Review**: what the NCR will say, then "Create and investigate".
- "Save as draft" is on every step; finished steps can be reopened from the tracker; answers
  survive a refresh (sessionStorage) until the NCR is created.
- People without the import right (e.g. production supervisor) see why and are told to ask a
  quality engineer or save a draft. The server checks `import_data` again on every call.
- No backend or schema change: `/imports`, `/imports/{id}/load`, `/imports/health`,
  `/ncrs/serial-check` and `/ncrs` already do the work. "Imports" leaves the left rail; the
  MES data tool stays in the Quality hub for weekly loads and undo.

## Reason
It removes the trip to another page without adding a step for the common case, and every
step has one decision and one primary button.

## Consequences
- The NCR does not yet record which import its evidence came from; the audit trail links them
  by time and person. A `source_import_id` on NCRs is the next step if auditors ask.
- A has_errors import stays in the MES data list until it is discarded there.
