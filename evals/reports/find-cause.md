# Find cause on the simulated cases, 2026-12-22

**Passed: 29 of 29 right** (gate: 80%). Fake plants with one planted cause each; the expected answer was written from the planted cause. Ranking only (code, no AI).

| Case | Result | Ranked first (up to 4) |
|---|---|---|
| 002-press-force-after-die-change | right | `param:ST20:force:above`, `tool:ST20:T-22` |
| 003-weld-current-after-tip-change | right | `param:ST10:current:below` |
| 004-torque-after-socket-change | right | `param:ST20:torque:above`, `tool:ST20:T-23` |
| 005-mould-temp-after-mould-change | right | `param:ST10:melt_temp:above`, `tool:ST10:D-13` |
| 006-coil-lot-hardness | right | `lot:coil:CL-202` |
| 007-resin-lot-moisture | right | `lot:resin:RS-33` |
| 008-fastener-lot-supplier | right | `lot:fastener:FS-7002` |
| 009-lot-with-decoy-tool-change | right | `lot:coil:CL-301` |
| 010-one-of-two-presses | right | `machine:ST20:M-20B` |
| 011-one-of-three-moulders | right | `machine:ST10:IM-3` |
| 012-machine-runs-hot | right | `param:ST20:force:above`, `machine:ST20:M-20B` |
| 013-worn-punch | right | `tool:ST20:T-27R` |
| 014-worn-insert | right | `tool:ST10:D-14W` |
| 015-new-operator-night-shift | right | `operator:ST30:OP39` |
| 016-operator-manual-station | right | `operator:ST30:OP38` |
| 017-tool-and-inspector-escape | right | `tool:ST20:T-24`, `lot:coil:CL-101`, `inspector:ST40:QI3` |
| 018-lot-and-inspector-escape | right | `lot:coil:CL-401`, `inspector:ST40:QI2` |
| 019-param-and-inspector-escape | right | `param:ST10:force:above`, `tool:ST10:D-15`, `inspector:ST40:QI1` |
| 020-alarms-on-the-timeline | right | `tool:ST20:T-25` |
| 021-coil-confound | right | `param:ST20:force:above`, `tool:ST20:T-26` |
| 022-current-low-with-lot-decoy | right | `param:ST10:current:below`, `tool:ST10:D-16` |
| 023-lot-plant-mould | right | `tool:IM:MO-2` |
| 024-lot-plant-too-few-lots | right | `tool:IM:MO-2`, `machine:IM:IM-1`, `machine:IM:IM-3`, `lot:resin:R-2` |
| 025-lot-plant-resin | right | `lot:resin:R-2` |
| 026-no-cause-background | right | nothing |
| 027-only-two-returned | right | `tool:ST20:T-28` |
| 028-two-drifts-one-cause | right | `param:ST20:force:above`, `tool:ST20:T-29` |
| 029-tool-refitted-later | right | `tool:ST20:T-30` |
| 030-lot-drives-param | right | `param:ST10:force:above`, `lot:coil:CL-701` |

## What changed on 22 Dec (first run of the day: 26 of 29)

Two weaknesses the cases found were fixed in `backend/app/modules/investigation/causes.py`:

- **Chance check before ranking (case 026).** With no real cause and 4 returned parts, 3 came from
  shift B and that shift's operators were ranked (0.4). A factor on parts is now ranked only if
  that many bad parts having it would happen by chance less than 1 in 1,000 times. Real causes in
  these cases are all below 1 in 10^15; the chance split was 1 in 22. Lot plants keep their own
  rule (at least 3 bad and 10 good lots).
- **Inspector escapes are judged against the other inspectors, beyond chance (case 019).** The
  old rule needed a 30-point gap in miss rate. When most bad parts are caught in-house every miss
  rate is small, so it missed an inspector who misses three times as often, even with 40 returned.
  Now: at least 3 returned parts passed, and a share of passed bad parts above the others' that
  chance gives less than 1 time in 100. No case blames an inspector it shouldn't (checked on all 29).

**Two cases were changed, and why.** 018 and 019 had 12 returned parts. At 12, the weak inspector's
numbers look like an ordinary inspector's by chance (p about 0.04 for both, in 009, 011, 018, 019),
so no method could name them without also blaming innocent people. They now have 25 returned, where
the signal is real (p below 0.001). This is a limit of the data, worth knowing: with a small
complaint, the app will not name an inspector, and should not.

Still seen, not scored: in 017 the coil lot CL-101 ranks second behind the real tool cause; it ran
on most parts after the tool change and a few background defects stop it being ruled out.
