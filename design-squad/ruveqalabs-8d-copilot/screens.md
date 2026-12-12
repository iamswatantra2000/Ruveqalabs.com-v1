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

---

# Round 4 · v2 rework (8 Dec 2026)

Figma page **"8D Copilot · v2 rework"** (21:1167), same file. v1 page untouched for comparison.

## Prototype
| Flow | Start | Link |
|---|---|---|
| Light · Home → NCR → 8D | 24:1557 | https://www.figma.com/proto/xDBuhKqFlWOUsk0iHNofk7?node-id=24-1557&starting-point-node-id=24-1557 |
| Dark · Home → NCR → 8D | 30:2032 | https://www.figma.com/proto/xDBuhKqFlWOUsk0iHNofk7?node-id=30-2032&starting-point-node-id=30-2032 |
Path: Home → stage strip / "All NCRs" → list → click row NCR-014 → peek → Continue → Find cause → "Draft 8D from 2 causes" (AI button) → Write 8D → step 2 or breadcrumb back. Tab "Needs me" → caught-up state. Sun/moon in the top bar jumps to the same screen in the other theme. Rail Home/NCRs work from every screen.

## Screens (Light · Dark)
| Screen | Light | Dark |
|---|---|---|
| Home · Today (QE) | 24:1557 | 30:2032 |
| NCR list · Open (grouped) | 22:1188 | 30:2248 |
| NCR list · Peek NCR-014 | 23:1346 | 30:2383 |
| NCR list · Needs me · all caught up | 23:1702 | 30:2599 |
| Workspace · 2 Find cause | 25:1637 | 30:2716 |
| Workspace · 3 Write 8D | 26:1741 | 30:2903 |

## Components (local, this page)
Stage track 21:1206 · Stage nav 21:1272 · Shell/Left rail v2 21:1357 · NCR row 22:1167 · Button v2 28:1873 (Ink style: Primary · Secondary · Ghost · AI × md/sm, Label text property; directions board 32:2880) · Shell/Top bar v2 28:1954 (Theme=Light/Dark).

## Known limitations
- The page wash is three gradients whose stops are Signal variables (bg/canvas, accent/subtle, ai/bg, ai/border). Code needs a matching CSS composition from existing tokens; Signal itself stays unedited.
- Button v2 (6px radius, AI gradient + glow) differs from Signal's button. Building it means an app-level button variant or a Signal update decision.
- Hover/pressed variants of Button v2 are not drawn.
