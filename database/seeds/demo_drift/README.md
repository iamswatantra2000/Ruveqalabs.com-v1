# demo_drift: a fake plant where two measurements go wrong

Pump housings PH-7, one machine (CNC-2), four measurements, ten days a file. Everything is made up.

| File | What it is |
|---|---|
| `quiet.csv` | ten steady days: the app must give no warning |
| `drifting.csv` | press force creeps up from day 4, screw torque drops at once on day 6 |
| `tool_changes.csv` | the new screwdriver bit, ten minutes before the torque drops |
| `answer_key.json` | what the app must find, worked out from the planted events and not by the app |
| `generate.py` | writes the four files; same output every time |

`backend/tests/integration/test_drift.py` loads them and checks every warning against the answer key.
