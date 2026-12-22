# Find cause on the simulated cases, 2026-12-22

**Passed: 26 of 29 right** (gate: 80%). Fake plants with one planted cause each; the expected answer was written from the planted cause. Ranking only (code, no AI).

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
| 017-tool-and-inspector-escape | right | `tool:ST20:T-24`, `operator:ST10:OP13`, `operator:ST20:OP23`, `operator:ST30:OP33` |
| 018-lot-and-inspector-escape | wrong: escape inspector:ST40:QI2 missed | `lot:coil:CL-401` |
| 019-param-and-inspector-escape | wrong: escape inspector:ST40:QI1 missed | `param:ST10:force:above`, `tool:ST10:D-15` |
| 020-alarms-on-the-timeline | right | `tool:ST20:T-25` |
| 021-coil-confound | right | `param:ST20:force:above`, `tool:ST20:T-26` |
| 022-current-low-with-lot-decoy | right | `param:ST10:current:below`, `tool:ST10:D-16` |
| 023-lot-plant-mould | right | `tool:IM:MO-2` |
| 024-lot-plant-too-few-lots | right | `tool:IM:MO-2`, `machine:IM:IM-1`, `machine:IM:IM-3`, `lot:resin:R-2` |
| 025-lot-plant-resin | right | `lot:resin:R-2` |
| 026-no-cause-background | wrong: made up a cause: ['operator:ST10:OP12', 'operator:ST20:OP22', 'operator:ST30:OP32'] | `operator:ST10:OP12`, `operator:ST20:OP22`, `operator:ST30:OP32`, `operator:ST40:OP42` |
| 027-only-two-returned | right | `tool:ST20:T-28` |
| 028-two-drifts-one-cause | right | `param:ST20:force:above`, `tool:ST20:T-29` |
| 029-tool-refitted-later | right | `tool:ST20:T-30` |
| 030-lot-drives-param | right | `param:ST10:force:above`, `lot:coil:CL-701` |

## What the 3 wrong cases show (left failing on purpose)

- **018, 019: an inspector who lets parts through is found only through the returned sample.**
  The app knows a part is bad only if it was caught or returned. With 12 returned out of about
  170 that slipped through, an inspector who misses 75% looks like the others. At BRK-220 it works
  because 12 of the 14 returned parts went past OP29. Idea: compare each inspector's catch rate
  on all parts of the window, not only on the known bad ones.
- **026: with no real cause and only 4 returned parts, a chance split is ranked.** 3 of the 4 came
  from shift B, so shift B's operators scored 0.4. Lot plants have a minimum (3 bad, 10 good);
  part plants have none. Idea: a minimum number of returned parts, or a chance check, before a
  factor is ranked.

Also seen (not scored): in 017, shift C's operators rank 2nd to 4th behind the real tool cause,
because the inspector who let parts through worked shift C. The tool still ranks first.

## How the cases were made

`evals/runner/make_cases.py` writes them; `plant_sim.py` builds each plant from its seed. A first
run (6 of 29) showed mistakes in the cases, not the app: inspection caught 95% so too few parts
came back, the base plant changed coil lot at nearly the same part as the tools (a real tie), and
an operator who always worked with the same shift as other operators could not be told apart.
Those cases were fixed before this run. No case was changed to fit the app's answer.
