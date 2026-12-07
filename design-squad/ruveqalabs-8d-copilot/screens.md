# Screens · 8D / CAPA Copilot v1 (round 2, 7 Dec 2026)

Figma page **"8D Copilot · v1 screens"** (0:1) in https://www.figma.com/design/xDBuhKqFlWOUsk0iHNofk7 holds every screen (round-2 frames from the Import and Home pages were moved here so the prototype can link across them; the two empty pages were removed).
Details per agent: `screens-leo.md`, `screens-zara.md` (page ids there are from before the move; node ids are unchanged).

## Prototype flow starts (present mode)
| Flow | Start node | Link |
|---|---|---|
| 1 · Import data | 10:689 | https://www.figma.com/proto/xDBuhKqFlWOUsk0iHNofk7?node-id=10-689&starting-point-node-id=10-689 |
| 2 · Complaint to closed 8D | 13:1000 | https://www.figma.com/proto/xDBuhKqFlWOUsk0iHNofk7?node-id=13-1000&starting-point-node-id=13-1000 |
| 3 · Floor containment | 6:358 | https://www.figma.com/proto/xDBuhKqFlWOUsk0iHNofk7?node-id=6-358&starting-point-node-id=6-358 |
| 4 · NCR list and Ask the MES | 13:1151 | https://www.figma.com/proto/xDBuhKqFlWOUsk0iHNofk7?node-id=13-1151&starting-point-node-id=13-1151 |

Flow 2 path: Home → New NCR (6:290) → Contain (4:2) → Confirm range → Find cause loading (12:592, auto after 1.8 s) → Find cause (4:107) → Draft 8D → Write 8D (5:92) → Submit → Approve (5:247) → Return → dialog (13:836) → Returned with comments (12:1469) → resubmit → Approve → Approve → Act and close (6:185) → Mark started → All done (9:607) → Close NCR → Home; Export 8D → Export preview (10:607) and back.

## Screen inventory by slice
| Slice | Screens (node id) | States |
|---|---|---|
| 1 Import | Upload 10:689 · Map 10:892 · Validate 12:879 · Done 12:1100 | empty, errors, success + toast |
| 2 Contain | New NCR 6:290 · Workspace 1 Contain 4:2 · Floor tablet 6:358 | unknown serials 13:1364 · floor all done 13:1442 |
| 3 Find cause | Workspace 2 4:107 + evidence drawer (past case removed) | loading 12:592 |
| 4 Write 8D | Workspace 3 5:92 | AI paused 12:1279 · returned with comment 12:1469 |
| 5 Approve, act, export | Approve 5:247 · Act and close 6:185 · Export 10:607 | author view 13:712 · return dialog 13:836 · all done 9:607 |
| 6 Home, list, Ask | Home 13:1000 · NCR list 13:1151 · Ask ⌘K 13:1698 / 13:1760 / 13:1852 | list empty 13:1649 · can't answer 13:1852 |
Light copies exist for the round-1 workspace screens (6:396–6:830) and Export (13:1492); round-2 states are dark only.

## Known limitations
- ⌘K overlays open centred without a dimmed background (plugin API can't set this). Set by hand on 13:1698, 13:1760, 13:1852: Top center, dim 40%, close on click outside.
- Left rail labels (Home · Investigations · Defects · Lines & machines · Reports · Data) don't match the v1 IA in flows.md (Home · NCRs · Imports · Ask the MES · Audit · Admin). Build the rail from flows.md; fix the Figma component in round 3.
- Chip set lacks Contained, Returned and Actions open; screens relabel existing chips. Add real variants in round 3.
- Customer and template names on Export ("OEM-A", "QF-8D-03 rev 3") are placeholders.
