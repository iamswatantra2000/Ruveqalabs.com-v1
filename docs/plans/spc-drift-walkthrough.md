# Drift warnings: Kavya's walkthrough

21 Dec 2026 · Kavya (junior quality engineer) · fake data, test copy, desktop size, light

**Read this first:** this is Claude acting as Kavya in a browser, not a real user. The planted drifts were
known beforehand, so it shows that the steps work, not that a newcomer would find them without help.

## In five lines
1. Tested: from the dashboard to a warning, the parts list, Raise an NCR, Mark as checked, the email, and who sees what.
2. Passed: all eight scenarios below. Both planted drifts were found, and nothing on the quiet days.
3. Biggest problem (now fixed): an NCR raised from the **press force** warning takes its suspect range from the screwdriver bit change (6 Dec), not from when the press started creeping (4 Dec).
4. Next: the list of parts to check can't be copied or downloaded for the line. Then: a settled warning's chart stops two days before the newest data, with no word why.
5. Who fixes them: Priya with Ingrid (1), Naina and Maya (2 and 3).

## Steps
| # | Did | Expected | Happened | Time |
|---|---|---|---|---|
| 1 | Signed in, opened Quality Intelligence | A way to drift warnings | "Drift warnings" tile, "No warnings" | under 1 s |
| 2 | Opened it after ten quiet days | Nothing to do | "Nothing is drifting · 4 measurements watched" | under 1 s |
| 3 | Next export loaded (ten drifting days) | Torque jump and press creep | Both, with "1 part outside" and "14 parts outside" | check took a few seconds |
| 4 | Looked for the email | One email to each QE | One each to the two people who get them, subject "2 measurements are drifting at Plant 1 · Line 3" | – |
| 5 | Opened the torque warning before the tool file came | What changed | "Nothing was recorded at OP30 in the 24 hours before." Clear: I'd phone the line | 2 s |
| 6 | Tool change file loaded, opened it again | The cause | "Tool change BIT-4 to BIT-5, 6 Dec 07:50, one minute before" | 2 s |
| 7 | Opened the press warning, Show more | Bad parts first | All 14 outside parts on top, in red | 2 s |
| 8 | Raise an NCR from it | Form filled in | Title, part, description, 14 serials all found; NCR made; warning checked off with it | about 1 min |
| 9 | Marked the torque warning checked with a reason | It leaves the open list | It did; tile says "No warnings" | 1 s |
| 10 | Same file loaded again | No second email | None | – |
| 11 | Supervisor (view only) | Sees, can't act | List and warning shown, no buttons, no email switch; acting refused | – |
| 12 | Quality head from the other company | Nothing of ours | No warnings; one warning and its parts "not found" | – |

## Acceptance scenarios
1. **Given** a measurement jumps or creeps, **when** the plant data is loaded, **then** I see it on the Quality page and get one email.
2. **Given** nothing changed, **when** data is loaded, **then** it says "Nothing is drifting" and sends nothing.
3. **Given** a warning, **when** I open it, **then** I see since when, how far from normal and the limit, and what changed around then.
4. **Given** nothing was recorded, **when** I open it, **then** it says so plainly instead of guessing.
5. **Given** parts are outside the limits, **when** I open the parts, **then** those come first.
6. **Given** a warning, **when** I raise an NCR, **then** it is filled in with the parts outside, and the warning is checked off with the NCR.
7. **Given** the same file twice, **when** it loads again, **then** nobody gets a second email.
8. **Given** I can only view, or work at another company, **when** I open drift warnings, **then** I can't act, or see nothing of this plant.

## Confusion log
| What | How bad | Who |
|---|---|---|
| NCR from the press force warning: "Tool BIT-5 at CNC-2" and a range from 6 Dec. The bit is for the screws, not the press, and the creep began 4 Dec. All 14 bad parts happen to be inside it | Slows me (I'd trust the wrong cause). **Fixed 21 Dec:** the suggested range now starts when the drift began; the bit's run is still there to pick | Priya, Ingrid |
| The parts list can't be copied or downloaded for the line to sort | Slows me | Naina, Maya |
| Torque warning after it settled: the chart ends 8 Dec while data runs to 10 Dec, no word why | Annoys me | Maya |
| The jump's start moved from 08:15 to 07:51 once the tool file came | Fine: closer to the truth. Worth one line in the docs | Tara's team |

## Answer key
- Torque jump at OP30 after the bit change: found, and tied to BIT-4 → BIT-5 once the tool file was loaded.
- Press force creep from 4 Dec: found, with all 14 parts outside the limits listed first.
- Quiet days: no warning.
I knew the answers beforehand, so this proves the path, not that it's easy to find.
