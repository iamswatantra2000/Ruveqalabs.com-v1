# Flows (Arjun, reviewed by Maya) — 8D / CAPA Copilot v1

Source: Architect Council blueprint (https://claude.ai/artifact/Toh3GLGmsbggwv4hsho2L3), spec tabs 04, 09, 11, 14, and the repo routes in `frontend/src/app`.
FigJam board: https://www.figma.com/board/vI9zr8edhA4Sf3dIS3xgCq/Untitled — Flow 0 navigation map and entry, Flow 1 flagship (complaint to closed 8D), Flow 2 data import, Flow 3 floor tablet containment, Flow 4 Ask the MES, Flow 5 investigation and AI draft sequence.

## 1. Information architecture

**Model:** left rail (232 px) + top bar (52 px), one shell for office roles. Floor tablet runs a separate, locked-down "floor mode" with no rail.
Why: QEs jump between NCRs, imports and Ask the MES all day; a persistent rail keeps every area one click away. The floor has one job, so it gets one screen.

```
(auth)  S01a Workspace → S01b Sign-in (email or employee ID) → S01c Password → S01e Plant picker
        S01d Invite / S01f Activate / S01g Forgot password / S01h Confirm device
(app)   Top bar: logo → Home · plant switcher · ⌘K Ask the MES · notifications (S16) · profile
        Left rail:
          Home (S02, role-based "needs me")
          NCRs
            NCR list (S08)
            New NCR (S09)
            NCR-xxx  (tabs, follow the state)
              Investigation (S10)
              Containment (S10 D3 panel)
              8D (S11 editor · S12 review for quality head)
              CAPA (S13)
              History (S15 panel, on every tab)
          Imports (S06 wizard, import history)
          Documents (S07)
          Ask the MES (S14, also ⌘K anywhere)
          Audit (S15 global, viewer/auditor)
          Admin: Plants & master data (S04) · Users & roles (S05) · Devices (floor tablets)
          Setup checklist (S03, admin until complete)
(floor) S01i Floor sign-in (employee ID + PIN) → Containment tasks → S01j Lock / switch user
Overlays (components, not routes): S01k Session expired · S01l Signature · evidence drawer · confirm dialogs
Output: S17 8D PDF
```

## 2. Core flows

### F0 Entry
S01a Workspace → enter plant code → S01b Sign-in → email or employee ID → S01c Password → (more than one plant) S01e Plant picker → S02 Home for the role.
- Failure: wrong password ×5 → account locked 15 min, message says when to retry and who can unlock.
- Failure: session idle 30 min → S01k overlay over the current screen; sign-in returns to the same place, unsaved text kept.
- Edge: new device → S01h Confirm device.

### F1 Data import (admin, QE)
S02 → Imports → S06 Upload (drag workbook or CSVs) → Detect (guessed table per file) → Map (auto-matched; saved template applied if headers match) → Validate (green / amber / red with row numbers) → Confirm (rows per table, date range, lines) → Load → toast "Data from 14–21 Nov is ready to investigate" → data-health card updated.
- Failure: red rows → Load disabled; "Download the list" of bad rows; fix the file and re-upload, or exclude amber rows.
- Failure: same file uploaded twice → detected by content hash; offer "Open the earlier import".
- Undo: roll back an import from import history (deletes its rows by job).

### F2 Complaint → NCR → investigation → containment (QE) — flagship
S02 → New NCR → S09 (customer, part, defect code, description, photos, paste serials) → validation → Create and investigate → S10 live step list (Trace → Compare → Changes → Past cases → PFMEA) → panels fill in as each step finishes → review the suspect range → Confirm range + block → containment tasks created → status Contained → Draft 8D unlocked.
- Failure: unknown serials → flagged inline in S09 with the list; QE removes or corrects them; Create stays disabled while any remain.
- Failure: no data for the period → S09 says which date range is missing and links to Imports.
- Failure: a step fails → that step shows its error and Retry; finished panels stay visible.
- Edge: QE leaves S10 → job keeps running; NCR list shows a live chip; notification "Investigation ready".
- Permission: viewer opens S10 → read-only; Confirm button replaced by "Only a QE or quality head can confirm containment."

### F3 Floor containment (operator, shared tablet)
Floor tablet (locked) → S01i Floor sign-in (employee ID + PIN) → Containment tasks for this plant → open a task (location, serial range, count) → sort → tick each bin/lot as checked → Done → S01j Lock or Switch user.
- Failure: wrong PIN ×5 → tablet shows "Ask your supervisor to reset your PIN".
- Edge: 2 min idle → auto-lock; the next person signs in with their own ID.
- Every tick records who and when; the QE sees progress live in S10.

### F4 Cited 8D → review → approve / return (QE, quality head)
S10 → Draft 8D → S11 shows progress → D2–D7 appear with iris "AI draft" badges and citation chips → click a chip → evidence drawer opens on the right → Accept / Edit / Delete per sentence; add D1 team and notes → gaps listed under "Insufficient evidence" → Submit (enabled when no AI sentence is unreviewed) → status In review → quality head notified → S12 Review (8D left, evidence right) → Approve → status Actions open; or Return with comment → status Investigating → QE notified, comments pinned to sections in S11.
- Failure: AI unavailable → findings still shown; banner "AI drafting is paused. Write the 8D yourself or retry."
- Permission: author opens S12 → Approve hidden: "You wrote this 8D, so another quality head must approve it."

### F5 CAPA → verify → close (QE, action owners, quality head)
S13 CAPA board (To do · In progress · Done · Verified) → D5/D7 actions become cards (owner, due date) → owners get email → owners move cards → all Done → status Verifying → QE attaches verification evidence per card → quality head closes → S17 PDF in the standard template; PFMEA/control-plan updates queued for the later PFMEA Gap Finder.
- Failure: verification fails → QE gives a reason → back to Actions open.
- Edge: overdue card → red chip + email to owner, then to quality head.

### F6 Ask the MES (any role)
⌘K or S14 → type or pick a suggested question → answer sentence + record table (+ genealogy tree for trace questions) → "How was this answered?" (plain words, SQL for experts) → Export CSV · Pin to NCR.
- Failure: can't answer → says so plainly and suggests a closer question it can answer; never guesses.
- Every answer shows the plant and date range used.

## 3. Screen inventory

| id | screen | purpose | key components | states |
|---|---|---|---|---|
| S01a–S01h | Auth screens | Get in safely | input, button, error text | default, loading, error, locked |
| S01i | Floor sign-in | Operator sign-in on tablet | ID + PIN keypad | default, error, locked |
| S01j | Floor lock / switch user | Hand the tablet over | lock screen | default |
| S01k | Session expired (overlay) | Re-auth without losing work | dialog | default, error |
| S02 | Home (QE, quality head, admin) | What needs me now | needs-me list, cards | default, empty, loading |
| S03 | Setup checklist | Empty tenant → first investigation | checklist, progress | default, success |
| S04 | Plants & master data | Structure | table, Excel upload | default, empty, error |
| S05 | Users & roles | Invite and assign | table, invite dialog | default, empty, no-permission |
| S06 | Import wizard | MES data in | stepper, mapping table, validation report | empty, loading, error, success |
| S07 | Documents | Past 8Ds, PFMEA, control plans | upload, list, tags | empty, loading, error |
| S08 | NCR list | Find NCRs | table, filters, status chips, live job chip | default, empty, loading |
| S09 | New NCR | Raise an NCR | form, serial paste, photo upload | default, error (unknown serials) |
| S10 | Investigation | Findings + containment | agent progress, 5 panels, charts, evidence drawer, D3 panel | loading (steps), partial, success, error per step, no-permission |
| S11 | 8D editor | Draft, edit, submit | section nav, AI draft block, citation chips, evidence drawer, gaps list | loading, success, AI-unavailable, returned-with-comments |
| S12 | 8D review | Approve or return | read-only 8D, evidence drawer, comment box | default, no-permission (author) |
| S13 | CAPA board | Tasks and verification | kanban, card, evidence upload | default, empty, overdue |
| S14 | Ask the MES | Trace questions | question box, answer, table, tree | empty (suggested questions), loading, success, can't-answer |
| S15 | History panel | Audit trail | timeline, actor filter | default, empty |
| S16 | Notifications panel | Alerts and reminders | list | default, empty |
| S17 | 8D PDF | Customer document | PDF preview | loading, success |
| F-T | Floor containment tasks | Sort and tick | big task cards, tick list | default, empty, done |

## 4. Interaction map (for Zara's prototype)

| from | trigger | target | transition | notes |
|---|---|---|---|---|
| S01b | submit | S01c | push | email or employee ID |
| S01c | submit (ok) | S01e / S02 | dissolve | plant picker only if >1 plant |
| S02 | click New NCR | S09 | push | primary action on QE home |
| S09 | click Create and investigate | S10 | push | blocked while unknown serials remain |
| S10 | after-delay | S10 panels | smart-animate | each step's panel appears as it completes |
| S10 | click a record link | evidence drawer | overlay (right) | close returns focus to the link |
| S10 | click Confirm range + block | confirm dialog → S10 Contained | overlay → dissolve | creates containment tasks |
| S10 | click Draft 8D | S11 | push | enabled only when Contained |
| S11 | click citation chip | evidence drawer | overlay (right) | hover shows popover preview |
| S11 | click Submit | S08 / S02 with toast | dissolve | disabled until all AI lines reviewed |
| S12 | click Approve | S13 | push | hidden for author |
| S12 | click Return | comment dialog → S08 | overlay → dissolve | comment required |
| S13 | drag card | S13 column | smart-animate | Verified needs evidence |
| S13 | click Close NCR | S17 | push | quality head only |
| any | ⌘K | S14 (overlay) | overlay | Esc closes |
| any | idle 30 min | S01k | overlay | keeps unsaved text |
| F-T | idle 2 min | S01j | dissolve | floor mode only |

## 5. Accessibility plan
- Targets: 24×24 px minimum on laptop; 48×48 px on the floor tablet (gloves).
- Focus order S10: step list → range panel → Confirm → factors → changes → past cases → PFMEA → Draft 8D.
- Focus order S11: section nav → first unreviewed sentence → Accept / Edit / Delete → next sentence; keyboard shortcuts A / E / D shown in a hint.
- Never colour alone: AI badge has the word "AI draft"; status chips carry text; overdue carries "Overdue".
- Contrast checked by Leo against Signal tokens (WCAG AA).

## 6. Responsive plan
- Laptop 1440×1024: all office screens (main size).
- Tablet 834×1194: floor mode only (F3); office screens reflow for viewing but are not designed for it in v1.
- No phone layouts (no phones on site).

## 7. Update 6 Dec — single workspace (supersedes the separate S10–S13 screens)
Figma screens: https://www.figma.com/design/xDBuhKqFlWOUsk0iHNofk7
- New NCR → creates the NCR and starts the investigation automatically.
- NCR workspace, one screen, step bar: 1 Contain → 2 Find cause → 3 Write 8D → 4 Approve (quality head) → 5 Act and close.
- Each step: one card, one answer, one primary action. Investigation progress is a one-line collapsed card. Evidence drawer (404 px, right) opens only from a citation chip.
- Floor tablet: separate floor mode, one task list with 48 px targets.
