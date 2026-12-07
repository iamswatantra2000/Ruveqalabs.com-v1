# Screens (Zara, round 2): Import · Home · List · Ask

Figma file: https://www.figma.com/design/xDBuhKqFlWOUsk0iHNofk7 · laptop 1440×900 · dark (Semantic mode "Dark" set explicitly on each frame) · Signal variables only · instances of `Button/*`, `Chip/*`, `Shell/Top bar`, `Shell/Left rail` from section 3:2 (page 0:1, not modified).

## Page "Import" (9:773)

| Screen | Node id | Status |
|---|---|---|
| S06 Import · 1 Upload (empty): dropzone, saved templates, recent imports (import history with Roll back) | 10:689 | hi-fi done |
| S06 Import · 2 Detect + Map: 5 sheets → tables, template "Line 3 export v2" applied, column mapping, Validate 78,798 rows | 10:892 | hi-fi done |
| S06 Import · 3 Validate (errors): 78,612 ok / 164 warnings / 22 errors, row numbers, Download the list, Load disabled | 12:879 | hi-fi done |
| S06 Import · 4 Done + data health: rows per table, date range, Undo, data-health card, toast "Data from 14–21 Nov is ready to investigate" | 12:1100 (health card 12:1233, toast 12:1266) | hi-fi done |

## Page "Home · List · Ask" (9:774)

| Screen | Node id | Status |
|---|---|---|
| S02 Home · QE: "Needs me" list (3), KPI strip, running investigation, data-health card, Ask the MES hint; New NCR primary | 13:1000 | hi-fi done |
| S08 NCR list: 8 NCRs, status chips, live "Investigating · step 3 of 5" job chip on NCR-MNS-2026-015 | 13:1151 | hi-fi done |
| S08 NCR list / empty | 13:1649 | hi-fi done |
| S14 Ask the MES · ⌘K suggested (empty state, first row "Ask the MES: …") | 13:1698 | hi-fi done (overlay panel 720 w) |
| S14 Ask the MES · answer: AI answer sentence + citations, record table, "How was this answered?", Export CSV, Pin to NCR | 13:1760 | hi-fi done |
| S14 Ask the MES · can't answer: says so, no guess, 3 closer questions | 13:1852 | hi-fi done |

## Prototype

Flow starting points:
- Page Import: **"Import data"** → 10:689 · https://www.figma.com/proto/xDBuhKqFlWOUsk0iHNofk7?node-id=10-689&starting-point-node-id=10-689
- Page Home · List · Ask: **"Ask the MES"** → 13:1000 · https://www.figma.com/proto/xDBuhKqFlWOUsk0iHNofk7?node-id=13-1000&starting-point-node-id=13-1000
- Page Home · List · Ask: **"Home and NCR list"** → 13:1151

Connections (read back after setting):
- Upload "Choose files" → Map (push left, 240 ms ease-out) → "Validate 78,798 rows" → Validate (push) → "Upload fixed file" → Done (dissolve 180 ms). Back on Map and "Back to Map" on Validate = Back. Done "Undo this import" → Upload.
- Home "View all NCRs" and rail "Investigations" hotspot → NCR list; list rail "Home" hotspot → Home.
- ⌘K: top-bar search hotspot, "Ask the MES ⌘K" button, Ask card, and key ⌘+K on Home and list → overlay 13:1698 (dissolve 180 ms). In the overlay: "Ask the MES: Where did coil lot ML-8815 go?" → swap to answer; "Why did the press force rise on 20 Nov?" → swap to can't-answer; closer question → swap back to suggestions. Close (×), Esc key and "Pin to NCR" → close overlay.

Not wired (API limit: prototype destinations must be on the same page):
- Home / list / empty "New NCR" → New NCR 6:290 (Leo's page 0:1).
- NCR list row NCR-MNS-2026-014 and Home "Confirm range" → Workspace 1 Contain 4:2.
- Import Done "Raise an NCR" → 6:290.
Fix options: Director moves my frames onto page 0:1 (or a shared "Prototype" page with copies) when Leo is done, then wires these 6 links.

Overlay position and background dimming are read-only in the plugin API: the overlay opens centred with no scrim. Set "Top center, 80 px offset + 40% dim, close on click outside" by hand in Figma on 13:1698, 13:1760, 13:1852.

Unreachable screens in the prototype: S08 empty (13:1649) is a state frame, reached by no link; New NCR and Workspace are not reachable from these pages (see above).
