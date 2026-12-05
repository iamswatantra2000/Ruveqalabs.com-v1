# Icons

Lucide v0.460.0 outline icons (ISC licence, see `LICENSE.txt`), copied unchanged except `stroke-width` set to **1.5** to match Signal. Each file is a single-ink 24×24 SVG drawn with `currentColor`: inline it (or use `lucide-react` with `strokeWidth={1.5}`) so it takes the text colour. Loaded through `<img>` it renders black; don't use it that way on dark grounds.

Sizes: `icon-sm` 16 px in dense UI and tables, `icon-md` 20 px in navigation and Floor mode. Navigation icons always sit beside a text label. Status icons always sit beside the status word, coloured `{status}-fg` or `{status}-solid`. No sparkle icon for AI: AI is marked by the iris chip and the word "AI".

In code: `npm i lucide-react@0.460.0`, then `<CircleCheck size={16} strokeWidth={1.5} aria-hidden />`. The React name is the PascalCase file name (`triangle-alert.svg` → `TriangleAlert`).

## Navigation

- `house.svg` — Home
- `clipboard-list.svg` — Investigations (8D)
- `package-x.svg` — Defects / NCRs
- `factory.svg` — Lines & machines
- `file-text.svg` — Reports
- `database.svg` — Data
- `history.svg` — Audit trail
- `settings.svg` — Settings
- `bell.svg` — Notifications
- `search.svg` — Search / ⌘K
- `command.svg` — Command bar hint
- `building-2.svg` — Plant switcher
- `chevrons-up-down.svg` — Switcher / select trigger
- `circle-user.svg` — User menu
- `panel-left-close.svg` — Collapse rail
- `panel-left-open.svg` — Expand rail
- `log-out.svg` — Sign out

## Status

- `circle-check.svg` — Success · closed, verified, within limit
- `triangle-alert.svg` — Warning · needs input, near limit
- `octagon-x.svg` — Danger · above USL/below LSL, failed, blocked
- `info.svg` — Info · in review, notice
- `circle-dashed.svg` — NCR draft
- `scan-search.svg` — NCR investigating
- `shield-check.svg` — NCR contained
- `eye.svg` — NCR in review
- `list-todo.svg` — NCR actions open
- `circle-dot-dashed.svg` — NCR verifying
- `clock-alert.svg` — Overdue
- `lock.svg` — No permission / read-only

## Actions

- `plus.svg` — Create
- `pencil.svg` — Edit
- `trash-2.svg` — Delete
- `check.svg` — Accept / confirm
- `x.svg` — Close / reject
- `undo-2.svg` — Undo
- `redo-2.svg` — Redo
- `refresh-cw.svg` — Regenerate / retry
- `copy.svg` — Copy
- `download.svg` — Export / download
- `upload.svg` — Upload
- `file-up.svg` — Import file
- `filter.svg` — Filter
- `arrow-up-down.svg` — Sort
- `arrow-up.svg` — Sorted ascending
- `arrow-down.svg` — Sorted descending
- `chevron-down.svg` — Expand / open
- `chevron-up.svg` — Collapse
- `chevron-left.svg` — Back
- `chevron-right.svg` — Next / breadcrumb separator
- `ellipsis.svg` — More actions
- `external-link.svg` — Open source record
- `link.svg` — Linked record
- `send.svg` — Submit for approval
- `paperclip.svg` — Attachment
- `printer.svg` — Print report
- `panel-right-open.svg` — Open evidence drawer
- `calendar.svg` — Date picker
- `clock.svg` — Time / timestamp
- `eye-off.svg` — Hide

## Quality & MES

- `wrench.svg` — Tool / die (T-42)
- `cog.svg` — Machine / station (ST20)
- `gauge.svg` — Process parameter (press force)
- `ruler.svg` — Measurement / spec limit
- `scan-barcode.svg` — Serial / scan part
- `package.svg` — Lot / batch
- `boxes.svg` — Suspect stock / quantity
- `truck.svg` — Shipment / customer return
- `badge-check.svg` — Operator certification valid
- `badge-alert.svg` — Operator certification expired
- `users.svg` — 8D team (D1)
- `target.svg` — Root cause (D4)
- `workflow.svg` — Ishikawa / cause tree
- `flask-conical.svg` — Lab test / validation
- `activity.svg` — Trend / SPC
- `chart-line.svg` — Line chart
- `chart-column.svg` — Bar chart
- `chart-column-decreasing.svg` — Pareto
- `thermometer.svg` — Temperature parameter
- `timer.svg` — Cycle time / duration

## AI & evidence

- `loader-circle.svg` — AI working (spinner, ai-solid)
- `square-terminal.svg` — Ask the MES · generated query
- `database-zap.svg` — MES query running
- `file-search.svg` — Evidence / source record
- `git-compare.svg` — Similar past cases
- `list-checks.svg` — Visible reasoning steps
- `message-square-text.svg` — Contextual ask box
- `cloud-off.svg` — AI unavailable
