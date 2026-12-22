# Defect Pareto: Kavya's walkthrough

22 Dec 2026 · Kavya (junior quality engineer) · fake data, scratch copy of the database, laptop and tablet size, light and dark

**Read this first:** this is Claude acting as Kavya in a browser, not a real user. The planted defects were
known beforehand, so it shows that the steps work, not that a newcomer would find them without help.

## In five lines
1. Tested: from the Quality Intelligence page to the Pareto, one defect, its parts, the part history, the filters, the download, and who sees what.
2. Passed: all scenarios below. "Done when" 9 of the plan is met, with the limit above.
3. Problems fixed: a week with no data was hidden ("none in the 2 weeks before" when week 48 was never loaded), and with four weeks loaded the pages took 1.0 to 2.1 s.
4. Left open: an address for a defect that isn't there shows a bare 404 with no way back.
5. Who fixes it: Maya (a "not found" screen for all the quality tools), then Naina.

## Steps
| # | Did | Expected | Happened |
|---|---|---|---|
| 1 | Signed in, opened Quality Intelligence | A way to the Pareto | "Defect Pareto" tile |
| 2 | Opened it | The worst defect first | "2 defects make 83% of rejected parts", cracks on top, burr marked Rising |
| 3 | Opened Burr | Since when and where | 60 parts in W49, none before, all at ST30 on BRK-220 |
| 4 | Read "2 weeks before" | W47 and W48 | It meant W46 and W47: W48 was not loaded, and nothing said so. **Fixed** |
| 5 | Show all 60 | Every part | 60 rows, and the page stayed where I was |
| 6 | Opened the first part | How it was made | Traceability Q&A: its stations, blank die B-07, coil, nut, "Failed, Burr" |
| 7 | Chose station QLAB | Only that station | "No rejected parts here", and what to try next |
| 8 | Chose 4 weeks | A shorter period | Same defects, as all the data is inside 4 weeks |
| 9 | Download | The list as CSV | Same numbers as the screen |
| 10 | Loaded week 48 | The missing week appears | 3 defects make 90%, burr still rising, against 3 earlier weeks |
| 11 | Supervisor, plant admin, other company | Sees; refused; nothing of ours | As expected |
| 12 | Opened a defect that isn't there | A way back | A bare 404 |

## Acceptance scenarios
1. **Given** a plant file with rejects, **when** I open the Pareto, **then** the worst defect is first and the title says how few defects make most rejects.
2. **Given** a defect that at least doubled this week, **when** I open the Pareto, **then** it is marked Rising.
3. **Given** a defect, **when** I open it, **then** I see it by week, by station and part number, and its parts.
4. **Given** a week with no data, **when** I open a defect, **then** the page names that week.
5. **Given** a file loaded twice, **when** I open the Pareto, **then** the counts don't change.
6. **Given** I work at another company, **when** I open the Pareto, **then** I see nothing of this plant.

## Speed (API on the Mac, scratch copy, 37,729 inspection rows, 5 runs each)
| Page | Before | After |
|---|---|---|
| List | 1.0 to 1.5 s | 0.43 to 0.46 s |
| One defect | 1.5 to 2.1 s | 0.58 to 0.63 s |

24 answers (two companies, every filter) were compared before and after the change: identical.
