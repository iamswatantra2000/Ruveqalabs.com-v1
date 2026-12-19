# demo_hsg40: a fake plant that only tracks lots

Moulded housings HSG-40, three machines (IM-1 to IM-3), no serial numbers. Everything is made up.

| File | What it is |
|---|---|
| `lots.csv` | one row per finished lot and place: pieces, machine, mould, resin lot, result |
| `mould_changes.csv` | when each mould went on |
| `answer_key.json` | what the app must find, worked out from the planted events and not by the app |
| `generate.py` | writes the three files; same output every time |

`backend/tests/integration/test_lot_plant.py` takes it from complaint to closed 8D and checks every number against the answer key.
