# demo_mes: fake process definitions for Rlabs Studio

Everything is made up. The format (`demo-mes/1`) is our own, not modelled on any vendor's product.

| File | What it is |
|---|---|
| `line3-processes.xml` | Line 3 today: 5 stations, 31 steps, 3 planted problems |
| `st40-v7.xml` | the torque station as it ran before |
| `st40-v7-after-upgrade.xml` | version 7 after an upgrade: 2 renamed steps, 1 moved query, same behaviour |
| `st40-v9-expected.xml` | what a good fix of version 8 looks like |
| `broken-stops-halfway.xml` | an export cut off in ST30 |
| `past-parts-st40.csv` | 4,812 parts, 24 Nov to 21 Dec 2026, with torque |
| `answer_key.json` | what a tool must find, written from what was planted |

```sh
python3 database/seeds/demo_mes/generate.py   # same files every run
python3 database/seeds/demo_mes/check.py      # tests the files against the answer key
```
**In this format** a check followed by one plain link (`always`) goes on when it passes; when it fails, the MES stops the part there.

Not covered: rework tries, other stations' measurements, background jobs.
