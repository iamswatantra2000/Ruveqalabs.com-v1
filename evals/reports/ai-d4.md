# The AI's D4 root-cause draft on the simulated cases, 2026-12-22

**Passed: 29 of 29 right** (gate 80%). Model `claude-sonnet-5-5`, the same prompt and request as the app. Fake data only.

- Sentences the app's check dropped (cited nothing, or a number not in its sources): **2 of 293**. Shown sentences all cite a source.
- Time per draft: half within 10 s, slowest 23 s.
- Tokens: 44,508 in, 43,170 out (thinking included): about **$0.52** for 29 drafts, $0.018 each.

| Case | Result | Dropped |
|---|---|---|
| 002-press-force-after-die-change | right | 0 |
| 003-weld-current-after-tip-change | right | 0 |
| 004-torque-after-socket-change | right | 0 |
| 005-mould-temp-after-mould-change | right | 0 |
| 006-coil-lot-hardness | right | 0 |
| 007-resin-lot-moisture | right | 0 |
| 008-fastener-lot-supplier | right | 0 |
| 009-lot-with-decoy-tool-change | right | 0 |
| 010-one-of-two-presses | right | 0 |
| 011-one-of-three-moulders | right | 0 |
| 012-machine-runs-hot | right | 0 |
| 013-worn-punch | right | 0 |
| 014-worn-insert | right | 0 |
| 015-new-operator-night-shift | right | 0 |
| 016-operator-manual-station | right | 0 |
| 017-tool-and-inspector-escape | right | 1 |
| 018-lot-and-inspector-escape | right | 0 |
| 019-param-and-inspector-escape | right | 1 |
| 020-alarms-on-the-timeline | right | 0 |
| 021-coil-confound | right | 0 |
| 022-current-low-with-lot-decoy | right | 0 |
| 023-lot-plant-mould | right | 0 |
| 024-lot-plant-too-few-lots | right | 0 |
| 025-lot-plant-resin | right | 0 |
| 026-no-cause-background | right | 0 |
| 027-only-two-returned | right | 0 |
| 028-two-drifts-one-cause | right | 0 |
| 029-tool-refitted-later | right | 0 |
| 030-lot-drives-param | right | 0 |

## What a person found reading them (22 Dec 2026)

- The drafts say what the evidence does not show: "a lead, not a confirmed cause" with too few
  lots (024), "the escape cause is not yet established" when no inspector was found, and no cause
  at all in 026. Escapes are written as a check that gave different results, not as a careless person.
- **The number check can drop a true sentence.** In 017 it dropped a fair sentence about coil lot
  CL-101 because "24" in the tool name "T-24" is not in that lot's finding. Safe side, but names
  with digits (tools, lots, machines) are read as numbers. Fix idea: ignore digits inside an
  id-like word the sources contain.
- **"Bad parts" is not explained in the facts.** In 026 the AI asked why a ruled-out finding
  speaks of 26 bad parts when the NCR has 4 returned: the other 22 were caught in house, and the
  facts given to the AI only say so when a containment range exists (N8). Fix idea: always give
  the in-house count when findings use it.
- Not covered: case 001 (needs the database), the D2 problem statement, and real plant data,
  which will be messier than these plants.

## Every draft, for a person to read

### 002-press-force-after-die-change: Cracks after die change at ST20, force above limit
- *occurrence*: Tool T-21 was changed to T-22 at ST20 on 17 Nov at 11:58, and all 12 returned parts (100%) were made with T-22, against 974 of 2,774 good parts (35%) in the same window. `F2, F2.E1, N3`
- *occurrence*: Force at ST20 went above the 195 kN limit on 11 of the 12 returned parts (92%), against 236 of 2,774 good parts (9%) in the same window. `F1, N3`
- *occurrence*: Examples of the high force are 002-001890 at 196.3 kN, 002-001932 at 196.6 kN and 002-002910 at 197.3 kN at ST20, all above the 195 kN limit. `F1.E1, F1.E2, F1.E3`
- *occurrence*: The data link the T-22 tool change to high ST20 force and to defect DEF-1 on part PN-002, line L1. The findings do not show how T-22 raised the force, so the mechanism is not yet confirmed. `F1, F2, N2`
- *escape*: No finding explains why the parts with force above 195 kN at ST20 were not stopped or detected before shipment, so the escape cause is not yet established. `N1, F1`
- *ruled_out*: Coil lot CL-101 is not a cause: 1,200 parts had coil lot CL-101 without tool T-22 at ST20, and none of them had the defect. `R1`
- *gap*: Was there a change record or approval for the T-21 to T-22 tool change at ST20 on 17 Nov at 11:58?
- *gap*: Was a first-off approval done after the tool change, and did it include ST20 force?
- *gap*: How did T-22 raise the ST20 force: tool condition, dimensions, setup or force settings?
- *gap*: Why did 9% of good parts (236 of 2,774) also exceed 195 kN without the defect, and why did 1 of the 12 returned parts not exceed 195 kN?
- *gap*: Did the ST20 force limit of 195 kN trigger an alarm or a stop, and was it active on 17 and 18 Nov?
- *gap*: Which end-of-line inspection or test was meant to detect DEF-1, and why did it not detect it?
- *gap*: Who was trained or certified to do the tool change and the first-off check at ST20?
- *gap*: Which parts made with T-22 between the tool change and containment are still in stock or shipped?

### 003-weld-current-after-tip-change: Weak welds after electrode tip change, current below limit
- *occurrence*: Current at ST10 fell below the 10 kA limit on the affected parts: 12 of the 12 returned parts (100%) were below 10 kA, against 645 of 2,511 good parts (26%) in the same window. `F1, N1`
- *occurrence*: Recorded readings on returned parts include 9.1 kA on 003-001930 (17 Nov 14:10), 9.6 kA on 003-001946 (17 Nov 14:26) and 9.3 kA on 003-002974 (18 Nov 07:34), all at ST10 against a 10 kA limit. `F1.E1, F1.E2, F1.E3`
- *escape*: No finding on why these parts escaped detection was provided, so the escape cause is not stated in this draft. `N3`
- *ruled_out*: Tool D-12 at ST10 is not a cause: 66 parts had tool D-12 at ST10 without current below 10 kA, and none of them had the defect. `R1`
- *ruled_out*: Operator [P1] at ST10 is not a cause: 510 parts had operator [P1] at ST10 without current below 10 kA, and none of them had the defect. `R2`
- *ruled_out*: Operator [P2] at ST20 is not a cause: 510 parts had operator [P2] at ST20 without current at ST10 below 10 kA, and none of them had the defect. `R3`
- *ruled_out*: Operator [P3] at ST30 is not a cause: 510 parts had operator [P3] at ST30 without current at ST10 below 10 kA, and none of them had the defect. `R4`
- *ruled_out*: Operator [P4] at ST40 is not a cause: 510 parts had operator [P4] at ST40 without current at ST10 below 10 kA, and none of them had the defect. `R5`
- *ruled_out*: Coil lot CL-101 is not a cause: 1,266 parts had coil lot CL-101 without current at ST10 below 10 kA, and none of them had the defect. `R6`
- *gap*: Why did current at ST10 drop below 10 kA? No change record, equipment maintenance record or setup record is provided for ST10 around 17-18 Nov.
- *gap*: Why were readings of 9.1, 9.6 and 9.3 kA at ST10, below the 10 kA limit, not stopped? Is there an automatic limit check or alarm on ST10 current, and was it active?
- *gap*: Was there a first-off approval or setup verification at ST10 before the 17 Nov 14:10 reading?
- *gap*: Is there a final inspection or end-of-line test that should detect DEF-1, and what were its results for serials 003-001930 to 003-002974?
- *gap*: Why did 645 of 2,511 good parts (26%) also have current below 10 kA without the defect? Is the 10 kA limit confirmed as the right limit for DEF-1?
- *gap*: Was a containment or quarantine action taken for other parts produced with ST10 current below 10 kA?

### 004-torque-after-socket-change: Loose joints after nut-runner socket change, torque above limit
- *occurrence*: The tool at ST20 was changed from T-21 to T-23 on 17 Nov at 11:58. `F2.E1`
- *occurrence*: All 12 of the 12 returned parts (100%) were built with T-23 at ST20, against 1,057 of 2,856 good parts (37%) in the same window. `F2, N3`
- *occurrence*: After the change, torque at ST20 went above the 28 Nm limit. The first affected part, 004-001827, read 28.3 Nm at 17 Nov 12:27, and 004-001856 read 28.5 Nm at 17 Nov 12:56. `F1.E1, F1.E2, F2.E1`
- *occurrence*: Torque above 28 Nm at ST20 was seen on 10 of the 12 returned parts (83%), against 174 of 2,856 good parts (6%) in the same window. This links the high torque to the returned parts with defect DEF-1. `F1, N1, N2`
- *escape*: The evidence given does not show why these parts were not stopped before shipment. 12 parts reached the customer, and the process data had recorded torque above the limit on parts such as 004-002748 (28.2 Nm at 18 Nov 03:48, limit 28 Nm). `N1, F1.E3`
- *ruled_out*: Coil lot CL-101 is not a cause: 1,200 parts had this lot without tool T-23 at ST20, and none of them had the defect. `R1`
- *gap*: Was a first-off approval or torque verification done after the T-21 to T-23 tool change at ST20 on 17 Nov at 11:58? Please provide the change record.
- *gap*: Was T-23 calibrated or verified before use at ST20? Please provide the record.
- *gap*: Why did T-23 give torque above 28 Nm? What is the mechanism?
- *gap*: What torque did the 2 returned parts not above 28 Nm record at ST20?
- *gap*: What is DEF-1, and how does it link to torque above 28 Nm? No defect description or failure-mode evidence was given.
- *gap*: Does the ST20 process have a torque limit alarm or automatic stop? Were readings such as 28.3 Nm, 28.5 Nm and 28.2 Nm flagged, and what reaction followed?
- *gap*: What end-of-line or outgoing inspection applied to these serials (004-001827 to 004-002907)? What did it check, and what method and inspector certification applied?
- *gap*: Why did 174 of 2,856 good parts with torque above 28 Nm not show the defect? Please provide a limit and specification review.

### 005-mould-temp-after-mould-change: Short shots after mould change, melt temperature above limit
- *occurrence*: The tool at ST10 was changed from D-11 to D-13 on 17 Nov at 11:58. `F2.E1`
- *occurrence*: All 12 returned parts ran on tool D-13, against 1,073 of 2,872 good parts (37%) in the same window. `F2, N3`
- *occurrence*: Melt temperature at ST10 was above the 250 C limit on 8 of the 12 returned parts (67%), against 100 of 2,872 good parts (3%). `F1`
- *occurrence*: Part 005-001800 was recorded at 251.3 C at 12:00 on 17 Nov, after the tool change, and parts 005-001952 (251.4 C) and 005-002905 (250.8 C) were also recorded above the limit. `F1.E1, F1.E2, F1.E3, F2.E1`
- *escape*: The 12 parts with DEF-1 reached the customer and were returned under complaint CC-005. `N1, N3`
- *escape*: Process data recorded melt temperature above the 250 C limit at ST10 for parts that later came back, but the evidence does not show that these readings stopped or flagged the parts. `F1.E1, F1.E2, F1.E3`
- *ruled_out*: Coil lot CL-101 is not a cause: 1,200 parts had CL-101 without tool D-13 at ST10 and none of them had the defect. `R1`
- *gap*: Is there a change record or first-off approval for the D-11 to D-13 tool change at ST10 on 17 Nov at 11:58, including the melt temperature setpoint check?
- *gap*: Did the process have an alarm or automatic stop for melt temperature above 250 C at ST10? If so, why did it not act on the readings above the limit?
- *gap*: What is the physical mechanism by which melt temperature above 250 C, or tool D-13, produces DEF-1?
- *gap*: Why do 12 of 12 returned parts ran on D-13 but only 8 of 12 had melt temperature above 250 C? Do the other returned parts have a different cause or a different contributing factor?
- *gap*: Why did 1,073 good parts also run on D-13? What distinguishes them from the returned parts?
- *gap*: What final inspection or test was done on these parts for DEF-1, and what method and detection capability did it have?
- *gap*: Why were readings above the limit not noticed on 17 Nov and 18 Nov? Who reviews process parameter data, and when?
- *gap*: Was the setpoint, heater calibration or tool-specific setup for D-13 checked?

### 006-coil-lot-hardness: Cracks from one hard coil lot
- *occurrence*: All 12 returned parts (100%) were built from coil lot CL-202, against 620 of 2,920 good parts (21%) from the same window. `F1, N3`
- *occurrence*: Part 006-001758 is recorded as using coil lot CL-202 on 17 Nov at 11:18, which ties the lot to the returned parts. `F1.E1`
- *occurrence*: The evidence points to coil lot CL-202 as the cause of defect DEF-2 on PN-006 from line L1. The mechanism by which the lot produced the defect is not yet shown. `F1, N1, N2`
- *escape*: No 'why it escaped' findings were provided, so the reason the defect was not caught before shipment cannot be stated from this evidence. `N1`
- *ruled_out*: Operator [P1] at ST10 is not a cause: 480 parts run by [P1] at ST10 without coil lot CL-202 had no defect. `R1`
- *ruled_out*: Operator [P2] at ST20 is not a cause: 480 parts run by [P2] at ST20 without coil lot CL-202 had no defect. `R2`
- *ruled_out*: Operator [P3] at ST30 is not a cause: 480 parts run by [P3] at ST30 without coil lot CL-202 had no defect. `R3`
- *ruled_out*: Operator [P4] at ST40 is not a cause: 480 parts run by [P4] at ST40 without coil lot CL-202 had no defect. `R4`
- *gap*: What property of coil lot CL-202 (material or supplier data) leads to defect DEF-2, and is there incoming inspection or certificate data for this lot?
- *gap*: Why were the 620 good parts from CL-202 not defective? What differs between them and the 12 returned parts?
- *gap*: Which inspection or test step should have detected DEF-2, and why did it not on these 12 parts?
- *gap*: Is there a change record, first-off approval or coil lot changeover record around 17 Nov for line L1?
- *gap*: Were other parts from coil lot CL-202 shipped to this or other customers, or are they still in stock?
- *gap*: The serial range 006-001758 to 006-002362 spans more than 12 serials. Were the other serials in the range built from CL-202 and checked?

### 007-resin-lot-moisture: Splay marks from one wet resin lot
- *occurrence*: All 12 returned parts (100%) were made with resin lot RS-33, against 598 of 2,898 good parts (21%) in the same window, so resin lot RS-33 is the leading candidate for why defect DEF-2 occurred on PN-007, line L1. `F1, N2, N3`
- *occurrence*: The material consumption record for serial 007-001654 shows resin lot RS-33 used on 17 Nov at 09:34. `F1.E1`
- *escape*: No 'why it escaped' finding was provided, so the reason the 12 parts with DEF-2 reached the customer is not yet established. `N1`
- *gap*: What property of resin lot RS-33 (supplier certificate, incoming inspection, moisture, storage or handling) differs from other lots, and how does it produce DEF-2?
- *gap*: Was a resin lot change recorded on line L1 before 17 Nov 09:34, and was a first-off approval done after the change?
- *gap*: Do the consumption records confirm RS-33 for all 12 serials from 007-001654 to 007-002227, not only 007-001654?
- *gap*: Why did 598 good parts made with RS-33 not show DEF-2? What differed in process settings, machine or timing for them?
- *gap*: Which inspection or test step on L1 should detect DEF-2, what is its method and detection capability, and why did it not catch these 12 parts?
- *gap*: Were other parts made with RS-33 shipped to this or other customers, and have they been contained?
- *gap*: Is there any 'why it escaped' finding, such as an inspector certificate, control plan step, or final inspection record, to support the escape statement?
- *gap*: No ruled-out factors (R…) were provided. Which other factors were checked and excluded?

### 008-fastener-lot-supplier: Stripped threads from one supplier fastener lot
- *occurrence*: All 12 of the 12 returned parts (100%) used fastener lot FS-7002, against 706 of 2,906 good parts (24%) in the same window. `F1, N3`
- *occurrence*: Serial 008-001233 is confirmed as consuming fastener lot FS-7002 in material_consumption row 9866 on 17 Nov at 02:33. `F1.E1`
- *occurrence*: Fastener lot FS-7002 is the likely cause of defect DEF-2 on part PN-008 on line L1; the evidence does not show how the lot produced the defect. `F1, N1, N2`
- *escape*: No finding on why the defect escaped was provided, so the escape cause is not established. `N1`
- *ruled_out*: Operator [P1] at ST10 is not a cause: 600 parts with [P1] at ST10 without fastener lot FS-7002 had no defect. `R1`
- *ruled_out*: Operator [P2] at ST20 is not a cause: 600 parts with [P2] at ST20 without fastener lot FS-7002 had no defect. `R2`
- *ruled_out*: Operator [P3] at ST30 is not a cause: 600 parts with [P3] at ST30 without fastener lot FS-7002 had no defect. `R3`
- *ruled_out*: Operator [P4] at ST40 is not a cause: 600 parts with [P4] at ST40 without fastener lot FS-7002 had no defect. `R4`
- *gap*: What is the defect mechanism linking fastener lot FS-7002 to DEF-2 (supplier data, material analysis, lot inspection)?
- *gap*: Why did 706 good parts also use fastener lot FS-7002 without the defect; what differs in those parts?
- *gap*: Was there a change in the fastener lot or supplier, and is there a change record or incoming inspection result for FS-7002?
- *gap*: Which inspection or test should have detected DEF-2 before shipment, and why did it not?
- *gap*: Was there a first-off approval or check for the fastener lot change on line L1?
- *gap*: Are there other parts or serials outside this NCR that used fastener lot FS-7002 and were shipped?

### 009-lot-with-decoy-tool-change: Bad coil lot; a die change at ST10 the same hour is a decoy
- *occurrence*: All 12 returned parts (100%) were made from coil lot CL-301, against 705 of 2,905 good parts (24%) in the same window, so coil lot CL-301 is the strongest candidate for why defect DEF-2 occurred on PN-009 at line L1. `F1, N1, N2`
- *occurrence*: The material consumption record shows serial 009-001024 used coil lot CL-301 on 16 Nov at 23:04, which ties the lot to the affected serial range. `F1.E1, N3`
- *escape*: No finding on why the defect escaped was provided, so the escape cause cannot be stated from the evidence. `N1`
- *ruled_out*: Tool D-19 at ST10 is not a cause: 1,250 parts had tool D-19 at ST10 without coil lot CL-301 and none of them had the defect. `R1`
- *gap*: What is it about coil lot CL-301 that led to DEF-2 (supplier material certificate, hardness, thickness, or coating results for this lot)?
- *gap*: Was there a coil lot change at the line before 16 Nov 23:04, and is there a change record or first-off approval for it?
- *gap*: Is there a mechanism that links the coil lot to the defect, or is this a correlation only? What did the lab analysis of returned parts show?
- *gap*: Do the other 11 returned serials have material consumption records showing CL-301? Only 009-001024 is cited.
- *gap*: Why did the defect escape? What inspection or control step at line L1 should have detected DEF-2, and what was its method and result for these serials?
- *gap*: Were other parts made from coil lot CL-301 shipped or still in stock, and have they been contained?
- *gap*: Is the inspector or operator training and certification for DEF-2 detection on record?

### 010-one-of-two-presses: Dents only from press M-20B
- *occurrence*: All 12 of the 12 returned parts (100%) with defect DEF-3 were processed on machine M-20B at ST20, against 1,437 of 2,937 good parts (49%) in the same window. `F1, N2, N3`
- *occurrence*: Production records confirm that returned serials 010-000131 and 010-000333 ran on M-20B on 16 Nov. `F1.E1, F1.E2`
- *occurrence*: M-20B at ST20 is the leading suspect for the DEF-3 occurrence, but the evidence does not show what changed on the machine or how it produced the defect. `F1, N1`
- *escape*: No finding on why the defect escaped was provided, so the escape cause is not established. `N1`
- *gap*: What changed on M-20B at ST20 (tool, setting, maintenance, material) before or during the 16 Nov window? Is there a change record?
- *gap*: What is the physical mechanism by which M-20B produces DEF-3? Has a failure analysis or process check on M-20B been done?
- *gap*: Was a first-off approval or setup verification recorded for M-20B at ST20 for these serials?
- *gap*: Why did the DEF-3 parts pass final inspection or outgoing checks? What was the inspection method and was it capable of detecting DEF-3?
- *gap*: Were the inspectors' certifications and training current for the DEF-3 check?
- *gap*: Were any other machines considered and ruled out? No ruled-out factors (R…) were provided.
- *gap*: Why do 1,437 good parts (49%) also come from M-20B? What distinguishes the good parts from the returned ones on that machine?

### 011-one-of-three-moulders: Flash only from moulding machine IM-3
- *occurrence*: All 12 of the 12 returned parts (100%) ran on machine IM-3 at ST10, against 942 of 2,942 good parts (32%) in the same window. `F1, N3`
- *occurrence*: Two of the returned parts are traced to IM-3 in the production records: 011-000128 on 16 Nov 08:08 and 011-000929 on 16 Nov 21:29. `F1.E1, F1.E2`
- *occurrence*: The evidence points to IM-3 at ST10 as the source of defect DEF-3 on PN-011 line L1. What changed on IM-3 and how it produced the defect is not yet established. `F1, N2`
- *escape*: No 'why it escaped' finding was provided, so the reason the defect was not caught before the parts reached the customer is not yet established. `N1`
- *ruled_out*: Coil lot CL-101 is not a cause: 1,600 parts had coil lot CL-101 without machine IM-3 at ST10, and none of them had the defect. `R1`
- *gap*: What changed on IM-3 at ST10 (setting, tooling, maintenance, repair) before or during the 16 Nov window? Is there a change record?
- *gap*: What is the physical mechanism by which IM-3 at ST10 produces DEF-3?
- *gap*: Why did 942 of 2,942 good parts also run on IM-3 at ST10 without the defect? Which condition separates good from defective parts?
- *gap*: What inspection or test is planned for DEF-3 at or after ST10, and why did it not detect these 12 parts?
- *gap*: Is there a first-off approval or process-check record for IM-3 at ST10 for the affected window?
- *gap*: Is there a control plan or FMEA entry for DEF-3 at ST10, and does it cover this failure mode?
- *gap*: Who inspected the affected parts, and what check method and training or certification applied?

### 012-machine-runs-hot: Press M-20B runs near the limit; parts over it crack
- *occurrence*: Returned parts were pressed at ST20 with force above the 195 kN limit: 9 of the 12 returned parts (75%) against 217 of 2,817 good parts (8%) in the same window. `F1, N1`
- *occurrence*: Examples are serial 012-000165 at 198 kN, serial 012-000327 at 197.5 kN and serial 012-002931 at 201.7 kN, all measured at ST20. `F1.E1, F1.E2, F1.E3`
- *occurrence*: All 12 of the 12 returned parts (100%) ran on machine M-20B at ST20, against 1,317 of 2,817 good parts (47%) in the same window, so the high force is linked to this machine. `F2, F2.E1, F2.E2`
- *occurrence*: The data link high ST20 force on M-20B to defect DEF-1 on part PN-012, line L1. The evidence does not show what made the force rise on M-20B or how the force produced the defect. `F1, F2, N2`
- *escape*: No finding on why the defect escaped was provided, so no escape cause can be stated yet. `N1`
- *gap*: What changed on M-20B at ST20 (tooling, setup, maintenance, calibration) to raise the force? Is there a change record?
- *gap*: Why were 3 of the 12 returned parts not above 195 kN at ST20?
- *gap*: What is the mechanism linking force above 195 kN to DEF-1?
- *gap*: Why did 217 of 2,817 good parts exceed 195 kN without the defect?
- *gap*: What is the force limit reaction plan at ST20, and did it trigger a stop or alarm for readings above 195 kN?
- *gap*: Was the 195 kN limit monitored automatically, or only recorded?
- *gap*: Which final inspection or end-of-line test covers DEF-1, and why did it not detect these parts?
- *gap*: Was a first-off approval done on M-20B before this production?
- *gap*: Are there findings or ruled-out factors (R…) for escape? None were provided.

### 013-worn-punch: Burrs after a refurbished punch went in at ST20
- *occurrence*: Tool T-27R at ST20 is the factor linked to defect DEF-4 on part PN-013 on line L1: all 12 of the 12 returned parts (100%) were run on it, against 1,529 of 2,929 good parts (52%) in the same window. `N2, N3, F1`
- *occurrence*: The equipment record shows a tool change at ST20 from T-21 to T-27R on 17 Nov at 05:18, so the tool change is the change that preceded the defective parts. `F1.E1, F1`
- *escape*: The findings provided contain no evidence on why the defect was not caught before the 12 parts reached the customer, so no escape cause is stated. `N1, N3`
- *ruled_out*: Coil lot CL-101 is not a cause: 800 parts had coil lot CL-101 without tool T-27R at ST20, and none of them had the defect. `R1`
- *gap*: What is the mechanism by which tool T-27R at ST20 produces DEF-4 (for example tool condition, setup or wear)?
- *gap*: Is there a change record or approval for the T-21 to T-27R tool change at ST20 on 17 Nov at 05:18?
- *gap*: Was a first-off approval or setup verification done after the tool change, and what did it check?
- *gap*: Why do 1,529 of 2,929 good parts (52%) also have T-27R at ST20 without the defect, and what differs between those parts and the 12 returned parts?
- *gap*: What inspection or test at or after ST20 is meant to detect DEF-4, and why did it not detect these 12 parts?
- *gap*: Was the detection method capable of finding DEF-4, and was it verified after the tool change?
- *gap*: Which other parts between serials 013-001515 and 013-002974 were shipped and are they contained?

### 014-worn-insert: Rough bore after a new cutting insert batch at ST10
- *occurrence*: Tool D-14W at ST10 was the factor linked to the defect: all 12 of the 12 returned parts (100%) ran on it, against 1,535 of 2,935 good parts (52%) in the same window. `F1, N3`
- *occurrence*: The tool at ST10 was changed from D-11 to D-14W on 17 Nov at 05:18, and this is the change tied to the returned parts with defect DEF-4. `F1.E1, N2`
- *escape*: No finding is available that explains why the defect was not caught before the parts reached the customer, so the escape cause is not yet established. `N1`
- *ruled_out*: Coil lot CL-101 is not a cause: 800 parts had coil lot CL-101 without tool D-14W at ST10, and none of them had the defect. `R1`
- *gap*: Was there a change record or approval for the tool change from D-11 to D-14W at ST10 on 17 Nov at 05:18?
- *gap*: Was a first-off or first-piece approval done after the tool change, and did it check for DEF-4?
- *gap*: What mechanism links tool D-14W to DEF-4 (e.g. tool geometry, wear, or setting)? Is there a measurement or inspection finding that confirms it?
- *gap*: Why do 1,535 of 2,935 good parts also show tool D-14W at ST10? What separates the good parts from the 12 defective ones?
- *gap*: What inspection or test at or after ST10 was meant to detect DEF-4, and why did it not detect it?
- *gap*: Is there any finding on why the defect escaped (check method, inspection frequency, control plan coverage)?

### 015-new-operator-night-shift: Missing clips when OP39 covers ST30 on shift C for a week
- *occurrence*: The defect DEF-5 on part PN-015 from line L1 is linked to operator [P1] at station ST30: all 12 of the 12 returned parts (100%) passed through [P1] at ST30, against 427 of 2,947 good parts (14%) in the same window. `N2, N3, F1`
- *occurrence*: The data shows a strong association with the [P1] at ST30 condition, but the findings do not show what in the ST30 step, its method, training or setup allowed the defect to form, so the mechanism is not yet established. `F1`
- *escape*: No finding was provided on why the 12 parts (serials 015-001084 to 015-001424) were not caught before they reached the customer, so the escape cause cannot be stated yet. `N1, N3`
- *ruled_out*: Operator [P2] at ST10 is not a cause: 480 parts had [P2] at ST10 without [P1] at ST30, and none of them had the defect. `R1`
- *ruled_out*: Operator [P3] at ST20 is not a cause: 480 parts had [P3] at ST20 without [P1] at ST30, and none of them had the defect. `R2`
- *ruled_out*: Operator [P4] at ST40 is not a cause: 480 parts had [P4] at ST40 without [P1] at ST30, and none of them had the defect. `R3`
- *ruled_out*: Coil lot CL-101 is not a cause: 1,920 parts had coil lot CL-101 without [P1] at ST30, and none of them had the defect. `R4`
- *gap*: What in the ST30 step (work instruction, method, tooling, setup, parameters) differed when [P1] ran it, and how does that produce DEF-5?
- *gap*: What is the training and certification record for [P1] at ST30, and was the method for this step defined and taught?
- *gap*: Was there any change (shift, tooling, setup, instruction, assignment) at ST30 around serials 015-001084 to 015-001424?
- *gap*: Was a first-off approval or setup check done at ST30 in this window?
- *gap*: Which inspection or test step should have detected DEF-5 on PN-015, and why did it not detect it on these 12 parts?
- *gap*: Why were only 12 parts returned when 427 parts of 2,947 good parts in the window also had [P1] at ST30? Were these parts checked for the defect?
- *gap*: Is the escape cause confirmed by evidence, such as inspection records, control plan or inspector certification?

### 016-operator-manual-station: Wrong orientation when OP38 covers ST30 on shift B
- *occurrence*: All 12 returned parts (100%) were processed by operator [P1] at ST30, against 426 of 2,945 good parts (14%) in the same window. `F1, N1, N3`
- *occurrence*: This makes operator [P1] at ST30 the strongest association with defect DEF-5 on PN-016, line L1; the evidence does not show what in the ST30 step, its method or its training let the defect form. `F1, N2`
- *escape*: No 'why it escaped' finding was provided, so the escape cause is not established in this section. `N1`
- *ruled_out*: Operator [P2] at ST10 is not a cause: 480 parts had operator [P2] at ST10 without operator [P1] at ST30, and none had the defect. `R1`
- *ruled_out*: Operator [P3] at ST20 is not a cause: 480 parts had operator [P3] at ST20 without operator [P1] at ST30, and none had the defect. `R2`
- *ruled_out*: Operator [P4] at ST40 is not a cause: 480 parts had operator [P4] at ST40 without operator [P1] at ST30, and none had the defect. `R3`
- *ruled_out*: Coil lot CL-101 is not a cause: 1,920 parts had coil lot CL-101 without operator [P1] at ST30, and none had the defect. `R4`
- *gap*: What specifically differs in how ST30 was run by operator [P1] (method, setup, tooling, work instruction)?
- *gap*: Was operator [P1] trained and certified for ST30, and when was it last verified?
- *gap*: Was there any change (process, tooling, shift, instruction) at ST30 before serials 016-001941 to 016-002313?
- *gap*: Which inspection or test after ST30 should detect DEF-5, and why did it not detect these 12 parts?
- *gap*: Was there a first-off approval or in-process check at ST30 for this window, and what were its results?
- *gap*: Do the other parts [P1] ran at ST30 outside the 12 returned include more DEF-5 units?
- *gap*: Why do 426 of 2,945 good parts also show operator [P1] at ST30 with no defect?

### 017-tool-and-inspector-escape: Burrs from tool T-24; inspector QI3 passes most of them
- *occurrence*: At ST20 the tool was changed from T-21 to T-24 on 17 Nov at 06:58. `F1.E1`
- *occurrence*: 11 of the 12 returned parts (92%) were made on T-24, against 1,448 of 2,947 good parts (49%) in the same window, so T-24 at ST20 is the leading cause of DEF-4 on PN-017. `F1, N2, N3`
- *escape*: At ST40 the visual inspection let the defect through: [P1] passed 7 of the 9 bad parts they inspected (78%), including 7 of the 12 returned parts. `F3, N1`
- *escape*: The other inspectors at ST40 passed 5 of 44 bad parts (11%), so the visual check gave very different results depending on who did it and did not detect DEF-4 reliably. `F3`
- *escape*: Records show VIS OK by [P1] at ST40 for 017-001335 on 17 Nov at 04:20, for 017-002453 on 17 Nov at 22:58 and for 017-002490 on 17 Nov at 23:35. `F3.E1, F3.E2, F3.E3`
- *gap*: Is there a change record or first-off approval for the T-21 to T-24 tool change at ST20 on 17 Nov at 06:58?
- *gap*: How does T-24 produce DEF-4 (for example tool condition, setup or wear)? No mechanism is given in the evidence.
- *gap*: Serial 017-001335 was recorded using coil lot CL-101 at 04:15, before the 06:58 tool change. Was it the one returned part not made on T-24, and what tool made it?
- *gap*: Can the effect of T-24 be separated from coil lot CL-101, for example with parts from T-24 on a different lot or from CL-101 on T-21?
- *gap*: Are the training, certification and visual qualification records for [P1] and the other ST40 inspectors on file and current?
- *gap*: Is there a defect limit sample or written acceptance criteria for DEF-4 at ST40, and was it available to inspectors?
- *gap*: Why did the other ST40 inspectors also pass 5 of 44 bad parts (11%)?
- *gap*: No ruled-out factors (R…) were provided. Which other factors were checked and excluded, and on what evidence?
- *dropped* (number not in its sources: 24): All 12 returned parts (100%) used coil lot CL-101, against 2,347 of 2,947 good parts (80%), so this lot is a weaker, possible contributing factor that is not yet separated from T-24.

### 018-lot-and-inspector-escape: Cracks from coil CL-401; inspector QI2 passes most of them
- *occurrence*: All 25 returned parts (100%) were built from coil lot CL-401, against 1,512 of 2,912 good parts (52%) in the same window, so CL-401 is the lead suspect for why the DEF-2 parts were made. `F1, N3`
- *occurrence*: The first returned serial, 018-001092, used coil lot CL-401 on 17 Nov at 00:12. CL-401 was also used on about half of the good parts, so the lot alone does not explain the defect and the mechanism is not yet shown. `F1.E1, F1`
- *escape*: Parts with DEF-2 passed the ST40 visual inspection. [P1] passed 11 of the 17 bad parts they inspected (65%), including 11 of the 25 returned parts, while the other inspectors passed 14 of 71 (20%). `F2, N1`
- *escape*: Serials 018-001933, 018-001978 and 018-001991 were each recorded VIS OK by [P1] at ST40 on 17 Nov. The gap in pass rates between inspectors shows the ST40 check did not give the same result for every inspector, and the reason is not yet established. `F2.E1, F2.E2, F2.E3, F2`
- *gap*: What about coil lot CL-401 (material properties, supplier certificate, incoming inspection) could produce DEF-2, and what mechanism links it to the defect?
- *gap*: Why were 1,512 of 2,912 good parts also built from CL-401 without the defect? What other process factor or parameter differed on the bad parts?
- *gap*: Is there a change record or a first-off approval for the changeover to coil lot CL-401 on line L1?
- *gap*: Does the ST40 work instruction define DEF-2 clearly, and is there a limit sample or defect photo at the station?
- *gap*: What are the training and certification records of [P1] and of the other ST40 inspectors for DEF-2 visual inspection?
- *gap*: Do the ST40 pass-rate figures cover the same time window, shift and lot mix for [P1] and the other inspectors?
- *gap*: No ruled-out factors (R…) were provided, so no ruled-out sentences were written. Which other factors (machine, tooling, method, environment) were checked and excluded?

### 019-param-and-inspector-escape: Force above limit after D-15; inspector QI1 misses them
- *occurrence*: On 17 Nov at 08:38 the tool at ST10 was changed from D-11 to D-15. `F2.E1`
- *occurrence*: All 25 returned parts (100%) were made with tool D-15, against 1,206 of 2,806 good parts (43%) in the same window. `F2, N3`
- *occurrence*: All 25 returned parts (100%) had force above the 340 kN limit at ST10, against 352 of 2,806 good parts (13%) in the same window. `F1, N3`
- *occurrence*: The first returned part, 019-001690, saw 343.4 kN at ST10 on 17 Nov at 10:10, and the last, 019-002996, saw 344 kN on 18 Nov at 07:56. `F1.E1, F1.E3`
- *occurrence*: The cause chain is: tool change to D-15 at ST10, then force above 340 kN at ST10, then parts with DEF-1 on PN-019, line L1. `F2.E1, F1, N2`
- *escape*: [P1] passed 14 of the 41 bad parts they inspected at ST40 (34%), including 14 of the 25 returned parts. `F3, N3`
- *escape*: The other inspectors at ST40 passed 11 of 153 bad parts (7%), so the ST40 visual check let defective parts through for several inspectors and at a much higher rate for [P1]. `F3`
- *ruled_out*: Coil lot CL-101 is not a cause: 1,000 parts had coil lot CL-101 without tool D-15 at ST10, and none of them had the defect. `R1`
- *gap*: Why does tool D-15 give force above 340 kN at ST10? 1,206 of 2,806 good parts also used D-15, so what separates the 25 returned parts from them?
- *gap*: Is there a change record or first-off approval for the D-11 to D-15 tool change on 17 Nov at 08:38?
- *gap*: Why did 352 good parts also exceed 340 kN at ST10? Is there an alarm, stop or reaction plan when force exceeds the limit?
- *gap*: Why were parts with force above 340 kN not stopped or held at ST10 before reaching ST40?
- *gap*: What is DEF-1, and how is it meant to be seen in the ST40 visual check? Is there a defect sample or limit sample at ST40?
- *gap*: What are the training and certification records for [P1] and the other ST40 inspectors for this defect?
- *gap*: Why does [P1]'s pass rate on bad parts (34%) differ from the other inspectors' (7%)? Consider the method, lighting, cycle time and instructions used at ST40.
- *gap*: Is there evidence on why the 25 returned parts span serials 019-001690 to 019-002996, and were all the parts in that range contained?
- *dropped* (number not in its sources: 25): All 25 returned parts passed the visual check (VIS) at ST40, and the three parts shown here (019-001690, 019-001725, 019-001739) were passed OK by [P1].

### 020-alarms-on-the-timeline: Tool T-25 is the cause; an alarm and maintenance nearby are not
- *occurrence*: The tool at ST20 was changed from T-21 to T-25 on 17 Nov at 06:58. `F1.E1`
- *occurrence*: All 12 of the 12 returned parts (100%) ran on tool T-25 at ST20, against 1,435 of 2,935 good parts (49%) in the same window, so T-25 at ST20 is the most likely cause of defect DEF-4 on part PN-020. `F1, N2, N3`
- *ruled_out*: Coil lot CL-101 is not a cause: 900 parts had coil lot CL-101 without tool T-25 at ST20, and none of them had the defect. `R1`
- *gap*: How did tool T-25 produce DEF-4? No finding gives the mechanism, such as tool condition, setting or wear.
- *gap*: Why did 1,435 of 2,935 good parts also run on T-25 without the defect? What differed for the 12 returned parts?
- *gap*: Is there a change record for the T-21 to T-25 tool change on 17 Nov at 06:58, and does it show a first-off approval?
- *gap*: What was the tool T-25 condition and setup at installation (identity, preset or measurement, release)?
- *gap*: Why it escaped: no findings were provided. What detection step at or after ST20 should have caught DEF-4, and why did it not? Check the control plan, inspection method, and inspector training or certification.
- *gap*: Why was a tool change at ST20 not followed by a check that would catch DEF-4 before shipment?
- *gap*: Which serial range was built on T-25, and was any of it contained before it reached the customer?

### 021-coil-confound: Coil CL-501 started before the die change and ran clean on the old die
- *occurrence*: Tool at ST20 was changed from T-21 to T-26 on 17 Nov at 11:58. `F2.E1, F2`
- *occurrence*: All 12 returned parts (100%) were made with tool T-26 at ST20, against 975 of 2,775 good parts (35%) in the same window. `F2, N3`
- *occurrence*: Press force at ST20 went above the 195 kN limit on 10 of the 12 returned parts (83%), against 254 of 2,775 good parts (9%). `F1`
- *occurrence*: Examples above the limit: 021-001837 at 196.9 kN, 021-001847 at 199.5 kN and 021-002956 at 198 kN. `F1.E1, F1.E2, F1.E3`
- *occurrence*: The data support this chain: the tool change to T-26 was followed by high ST20 force, and the parts made this way showed DEF-1. `F1, F2, F2.E1, N2`
- *escape*: No finding was given that explains why the parts were not caught, so no escape cause is stated. `N1`
- *ruled_out*: Coil lot CL-501 is not a cause: 500 parts had this lot without tool T-26 at ST20 and none had the defect. `R1`
- *gap*: What in tool T-26 or its setup raised the ST20 force (dimension, wear, setting)?
- *gap*: Is there a change record or approval for the T-21 to T-26 change on 17 Nov at 11:58?
- *gap*: Was a first-off approval done after the tool change, and what did it check?
- *gap*: Did the process alarm or react when ST20 force went above 195 kN, and was the limit enforced?
- *gap*: Why did the 10 parts above 195 kN pass final inspection and ship, and what check was meant to catch DEF-1?
- *gap*: Why did 2 of the 12 returned parts have force within the limit, and what else do they share?
- *gap*: Why were 254 good parts above 195 kN not found with the defect, and were they checked?

### 022-current-low-with-lot-decoy: Current low after tip change; coil changed 50 parts earlier
- *occurrence*: A tool change at ST10 from D-11 to D-16 was recorded on 17 Nov at 11:08. `F2.E1, F2`
- *occurrence*: All 12 of the 12 returned parts (100%) were made with tool D-16 at ST10, against 726 of 2,476 good parts (29%) in the same window. `F2, N3`
- *occurrence*: Current at ST10 was below the 10 kA limit on all 12 of the 12 returned parts (100%), against 617 of 2,476 good parts (25%) in the same window. `F1, N3`
- *occurrence*: Examples of low current at ST10 are 9.4 kA on 022-001908 at 17 Nov 13:48, 9.5 kA on 022-001962 at 17 Nov 14:42 and 9.6 kA on 022-002902 at 18 Nov 06:22. `F1.E1, F1.E2, F1.E3`
- *occurrence*: The likely cause chain is: the tool change to D-16 at ST10, then current below 10 kA at ST10, then defect DEF-1 on the returned parts. The evidence shows the link between tool D-16, low current and the returned parts, but it does not show the mechanism between them. `F1, F2, F2.E1, N2`
- *escape*: No finding on why the defect escaped was provided, so the escape cause is not stated here. `N1`
- *ruled_out*: Coil lot CL-601 is not a cause: 50 parts had coil lot CL-601 without tool D-16 at ST10, and none of them had the defect. `R1`
- *gap*: Is there a change record or approval for the tool change from D-11 to D-16 at ST10 on 17 Nov at 11:08?
- *gap*: Was a first-off approval done after the tool change, and did it check current at ST10?
- *gap*: Why did tool D-16 give current below 10 kA? Is there a tool or setup finding?
- *gap*: Why do 617 of 2,476 good parts (25%) also show current below 10 kA, and why did those parts not have the defect?
- *gap*: Was there an alarm or reaction plan for current below the 10 kA limit at ST10? Why did it not stop the parts?
- *gap*: What final inspection or test was done for DEF-1, and why did it not detect these 12 parts?
- *gap*: Do the 12 serials 022-001908 to 022-002902 cover all parts made with D-16, and has the containment scope been checked?

### 023-lot-plant-mould: Lot plant: short shots after mould MO-2
- *occurrence*: Tool MO-2 at IM is the cause finding for defect DEF-6 on part PN-023, line L1: all 8 of the 8 returned lots (100%) were run with it, against 22 of 52 good lots (42%) in the same window. `F1, N1, N2`
- *occurrence*: The equipment log shows a tool change at IM from MO-1 to MO-2 on 17 Nov at 11:58, so MO-2 entered the process as a change. `F1.E1`
- *escape*: No finding on why the defect escaped was given, so the escape cause is not yet established. `N1`
- *ruled_out*: Machine IM-1 at IM is not the cause: 10 lots ran on IM-1 without tool MO-2 and none of them had the defect. `R1`
- *gap*: What is the mechanism by which tool MO-2 produces DEF-6 (for example tool geometry, wear or setup)?
- *gap*: Is there a change record or approval for the MO-1 to MO-2 tool change on 17 Nov at 11:58?
- *gap*: Was a first-off approval or verification done after the tool change, and what did it check?
- *gap*: Why did 22 of 52 good lots run with MO-2 without the defect?
- *gap*: What inspection or control was in place for DEF-6 on PN-023, and why did it not detect the defect?
- *gap*: What are the escape findings (detection method, inspection records, inspector qualification) for the 8 returned parts?

### 024-lot-plant-too-few-lots: Lot plant with 9 lots: too few to rank, must say so
- *occurrence*: Both returned lots, 024-L000005 and 024-L000006, were made on tool MO-2 at IM: 2 of 2 returned lots (100%) against 2 of 7 good lots (29%) in the same window. `F1, N3`
- *occurrence*: The tool at IM was changed from MO-1 to MO-2 on 16 Nov 10:58. Lot 024-L000005 ran at 11:00 and lot 024-L000006 at 12:00 on 16 Nov. `F1.E1, F3.E1, F2.E1`
- *occurrence*: Machines IM-1 and IM-3 and resin lots R-2 and R-3 each appear in only 1 of the 2 returned lots, so none of them is common to both returns. `F2, F3, F4, F5`
- *occurrence*: The tool MO-2 link is a lead, not a confirmed cause. The finding is not scored because there are too few lots, and no evidence shows how MO-2 produced defect DEF-6. `F1, N2`
- *escape*: No finding explains why the DEF-6 parts were not caught before the customer returned 2 parts, so the escape cause is not yet established. `N1`
- *gap*: Why it escaped: no finding is given. What inspection or test at IM or final should have detected DEF-6, and why did it not?
- *gap*: Was a first-off approval done after the MO-1 → MO-2 tool change on 16 Nov 10:58, and what did it check?
- *gap*: Is there a change record or tool-change approval for MO-1 → MO-2?
- *gap*: What is the physical mechanism by which MO-2 could cause DEF-6 (for example a tool inspection or dimensional report on MO-2)?
- *gap*: Can more lots be added, including lots made on MO-1 and MO-2, to allow the tool finding to be scored?
- *gap*: No ruled-out factors (R…) were provided. Should IM-1, IM-3, R-2 and R-3 be formally ruled out, and on what evidence?
- *gap*: Were all returned parts from lots 024-L000005 and 024-L000006, and were any other lots made on MO-2 shipped?
- *gap*: The escape 5-Why has only one step because there is no evidence. What detection controls and inspection records exist for PN-024 on line L1?

### 025-lot-plant-resin: Lot plant: sink marks from resin lot R-2
- *occurrence*: Resin lot R-2 was the common factor in the returned lots: all 8 of the 8 returned lots (100%) used it, against 22 of 82 good lots (27%) in the same window. `F1, N1`
- *occurrence*: One affected lot, 025-L000031, is recorded as consuming resin lot R-2 on 17 Nov 13:00 (material_consumption row 95). `F1.E1, N3`
- *occurrence*: The evidence links resin lot R-2 to defect DEF-6 on part PN-025, line L1, but it does not show what in R-2 or its processing produced the defect. `F1, N2`
- *escape*: No finding on why the defect escaped was provided, so no escape cause can be stated from the evidence. `N1`
- *gap*: What property of resin lot R-2 (for example supplier certificate, moisture, or viscosity) differed from the other lots?
- *gap*: Was there a change record for the resin lot change or for the line L1 process settings around 17 Nov?
- *gap*: Why did 22 of 82 good lots also use R-2 without the defect? What other factor is needed for DEF-6 to occur?
- *gap*: No finding on why it escaped was provided. What inspection, test, or control was meant to detect DEF-6 before shipment, and what did it show for the 8 affected lots?
- *gap*: No ruled-out factors (R…) were provided. Which other factors were checked and excluded?
- *gap*: Does the material_consumption record for the other 7 affected lots confirm R-2 usage? Only 025-L000031 is cited.

### 026-no-cause-background: Random background defects only: nothing should be ranked
- *ruled_out*: Coil lot CL-101 is not a cause: it was on 22 of the 26 bad parts, but it was also on 85% of the good parts, so this overlap could be chance. `R1`
- *gap*: No 'why it happened' findings were provided for the occurrence of DEF-7 on PN-026, line L1. What change, process condition or failure mode produced the defect?
- *gap*: No 'why it escaped' findings were provided. Which inspection, test or check should have detected DEF-7 before shipment, and why did it not?
- *gap*: R1 refers to 26 bad parts, but N3 lists 4 affected parts on this NCR. What is the relationship between the 26 bad parts and the 4 returned parts, and over what population was the 85% of good parts measured?
- *gap*: What is DEF-7 (defect description) and what is the detection method and criteria for it?
- *gap*: Is there a change record (material, tooling, process parameters, or setup) for line L1 around the production of serials 026-000637 to 026-002032?
- *gap*: Is there a first-off approval or setup verification record for the affected production?
- *gap*: Are there inspection records and inspector certification or training records for the affected serial range?

### 027-only-two-returned: Clear tool cause with only two returned parts
- *occurrence*: Tool T-28 was fitted at ST20 in a tool change from T-21 on 17 Nov at 15:18. `F1.E1`
- *occurrence*: Both returned parts (2 of 2, 100%) ran on tool T-28 at ST20, against 963 of 2,963 good parts (33%) in the same window, so the defect DEF-4 is linked to T-28 at ST20. `F1, N1, N2`
- *escape*: No finding on why the defect escaped was given, so the escape cause is not stated here and is open. `N1, N3`
- *ruled_out*: Coil lot CL-101 is ruled out: 1,400 parts had coil lot CL-101 without tool T-28 at ST20, and none of them had the defect. `R1`
- *gap*: Why did T-28 produce DEF-4 at ST20? No finding on the mechanism (for example wear, setup, geometry or tool condition) was given.
- *gap*: Was there a change record or approval for the T-21 to T-28 change at ST20 on 17 Nov at 15:18?
- *gap*: Was a first-off approval or setup check done after the tool change, and what did it check?
- *gap*: What inspection or test at or after ST20 is meant to detect DEF-4, and why did it not detect it on serials 027-002182 to 027-002712?
- *gap*: Was the T-28 tool change covered by any control plan or reaction plan step?
- *gap*: No 'why it escaped' finding was provided. Which detection controls and inspector records need to be reviewed?

### 028-two-drifts-one-cause: Both stations drift up at once; only ST20 above limit causes cracks
- *occurrence*: On 17 Nov at 06:58 the tool at ST20 was changed from T-21 to T-29. `F2.E1`
- *occurrence*: All 12 returned parts, 100%, were made with tool T-29 at ST20, against 1,233 of 2,733 good parts (45%) in the same window. `F2, N3`
- *occurrence*: The ST20 force was above the 195 kN limit on 12 of the 12 returned parts (100%), against 308 of 2,733 good parts (11%) in the same window. `F1`
- *occurrence*: Examples of force above the limit: 028-001705 at 196.4 kN, 028-001713 at 197.3 kN and 028-002816 at 195.8 kN. `F1.E1, F1.E2, F1.E3`
- *occurrence*: The likely cause chain is the change to T-29 at ST20, then force above 195 kN at ST20, then DEF-1 on part PN-028. Neither factor alone is unique to the defective parts, because good parts also had T-29 or force above the limit. `F1, F2, F2.E1, N2`
- *escape*: No finding on why the defect escaped was provided, so the escape cause is still open. The customer returned 12 parts with DEF-1. `N1, N3`
- *ruled_out*: Coil lot CL-101 is not a cause: 900 parts had CL-101 without tool T-29 at ST20, and none of them had the defect. `R1`
- *gap*: Why was the tool changed from T-21 to T-29 at ST20 on 17 Nov at 06:58, and is there a change record?
- *gap*: Was there a first-off or setup approval after the tool change, and did it include a force check against 195 kN?
- *gap*: How does tool T-29 raise the ST20 force, and how does force above 195 kN lead to DEF-1? No mechanism is in the evidence.
- *gap*: Why did 308 of 2,733 good parts have force above 195 kN and 1,233 of 2,733 have T-29 without the defect?
- *gap*: Is there force monitoring, an alarm or a stop at ST20, and why did it not stop parts above 195 kN?
- *gap*: What inspection or final test is meant to detect DEF-1, and why did it not detect these 12 parts?
- *gap*: Were other parts made with T-29 or with force above 195 kN shipped, and have they been contained?

### 029-tool-refitted-later: Tool T-30 fails twice, once at first fit and again when refitted
- *occurrence*: Tool T-30 at ST20 is the factor linked to defect DEF-4 on part PN-029 on line L1: all 12 of the 12 returned parts (100%) ran on T-30, against 1,332 of 2,932 good parts (45%) in the same window. `N2, N3, F1`
- *occurrence*: T-30 was fitted at ST20 twice, replacing T-21 on 16 Nov at 19:18 and T-31 on 17 Nov at 18:38. `F1.E1, F1.E2`
- *occurrence*: The evidence shows T-30 as the common factor on every returned part, but it does not show what about T-30 produced DEF-4; that mechanism is not yet established. `F1`
- *escape*: No finding on why the defect escaped was provided, so the escape cause cannot be stated from the evidence. `N1`
- *ruled_out*: Operator [P1] at ST10 is not a cause: 40 parts with [P1] at ST10 and without T-30 at ST20 had no defect. `R1`
- *ruled_out*: Operator [P2] at ST20 is not a cause: 40 parts with [P2] at ST20 and without T-30 at ST20 had no defect. `R2`
- *ruled_out*: Operator [P3] at ST30 is not a cause: 40 parts with [P3] at ST30 and without T-30 at ST20 had no defect. `R3`
- *ruled_out*: Operator [P4] at ST40 is not a cause: 40 parts with [P4] at ST40 and without T-30 at ST20 had no defect. `R4`
- *ruled_out*: Coil lot CL-101 is not a cause: 1,000 parts from CL-101 without T-30 at ST20 had no defect. `R5`
- *gap*: What about T-30 (wear, setup, offset, condition) produced DEF-4? No tool inspection or measurement result is provided.
- *gap*: Was there a change record or first-off approval after each T-30 fit on 16 Nov 19:18 and 17 Nov 18:38?
- *gap*: Why was T-30 fitted a second time on 17 Nov at 18:38, after it replaced T-21 on 16 Nov?
- *gap*: Why did 1,332 of 2,932 good parts (45%) also run on T-30 without the defect?
- *gap*: Which inspection or test step should have detected DEF-4, and why did it not catch these 12 parts?
- *gap*: Is there any 'why it escaped' finding, such as inspection method, inspector certification or control plan coverage?

### 030-lot-drives-param: Hard coil CL-701 pushes ST10 force over the limit (6,000 parts)
- *occurrence*: All 12 returned parts of PN-030 on line L1 (serials 030-002165 to 030-003478) with defect DEF-1 were pressed at ST10 with force above the 340 kN limit. `N2, N3, F1`
- *occurrence*: The recorded forces were 345.2 kN (030-002165), 344.8 kN (030-002311) and 341.6 kN (030-003478), all above the 340 kN limit. `F1.E1, F1.E2, F1.E3`
- *occurrence*: Only 322 of 5,713 good parts (6%) in the same window were above 340 kN, so over-limit force at ST10 is strongly linked to DEF-1. `F1`
- *occurrence*: All 12 returned parts also used coil lot CL-701, against 1,713 of 5,713 good parts (30%). This is a weaker link, and the evidence does not show how the coil lot changed the ST10 force. `F2, F2.E1`
- *escape*: No finding is available that explains why the over-limit parts were not stopped or detected before shipment, so the escape cause is not established. `N1`
- *gap*: Was the ST10 force limit of 340 kN monitored with an alarm or automatic stop? If yes, why did it not stop parts at 345.2, 344.8 and 341.6 kN?
- *gap*: Why were 322 good parts above 340 kN but not defective? Is there a force-related tolerance or a combined factor?
- *gap*: What is the mechanism linking coil lot CL-701 to higher ST10 force (hardness, thickness, certificate data)? Is there an incoming inspection record for CL-701?
- *gap*: Was there a change in tooling, press setup, or setpoints at ST10 before 17 Nov? Is there a change record or first-off approval?
- *gap*: What end-of-line or final inspection was applied for DEF-1, and why did it not detect these 12 parts?
- *gap*: Were any ruled-out factors (R…) assessed? None were provided, so no ruled-out sentences could be written.

