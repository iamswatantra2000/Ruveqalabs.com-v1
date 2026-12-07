- [Tanvi] The design screens were drawn before the data existed and disagree on serial format, ML-8815's dates and the number of causes; write the dataset spec before mock data spreads further (landing, Docs and Figma already carry three serial styles).
- [Tanvi] Ingestion, mesdata and investigation are empty stubs, and spec tab 10 has DDL only for process_parameters; the other six MES tables' columns need a backend decision before slice 1.
- [Tanvi] Pinning one number on a screen (first serial 0047812) fixes how much history can exist; check what the pinned IDs imply about the serial counter before promising months of history.
- [Tanvi] A planted escape cause (an inspector who catches few cracks) also biases every other comparison made on detected defects; known-answer checks must compare within a shift or inspector, and the AI analysis will need the same care.
- [Tanvi] xlsxwriter with fixed `created` properties gives byte-identical workbooks across runs (37 files verified), so checksums can gate the fixtures.

## 7 Dec · T0.10 sign-in + NCR list, T0.11 CI
- The demo seed's upsert only refreshed the password, so changing OP29 → QE07 in code left OP29 in existing databases; sign-in with QE07 failed until the upsert also set `employee_id` and `display_name`. Seeds that "update on re-run" must update every field they own.
- A `*/` inside a JSDoc path (`modules/*/schemas.py`) ends the comment; tsc's errors point far from the cause.
- The React compiler lint rule rejects reading a `{ a: useRef() }` object during render; keep refs as separate variables.
- The browser pane's launcher couldn't run `make` (getcwd not permitted); the API runs from the shell with `make api`.
- CI rehearsal: a fresh pgvector container + `00_roles.sh` + full pytest passed 78/78 before the workflow was pushed.
