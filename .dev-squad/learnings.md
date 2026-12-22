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
- Postgres: "COPY FROM not supported with row-level security". Stage into a temp table created `AS SELECT … WITH NO DATA`, then INSERT … SELECT.
- The demo generator's `--no-history` rewrites committed `broken/*`, `answer_key.json` and `checksums.txt`; CI must run the full generation + `git diff --exit-code`. Bug for Tanvi: `--no-history` should not touch committed fixtures.
- Header detection by "first all-text row" picked b10's "exported by…" banner; "the all-text row with the most filled cells in the first 10 rows" is right for every variant.
- SQLAlchemy 2.1 deprecates `.distinct(col)` for DISTINCT ON; use `.ext(postgresql.distinct_on(col))`.
- Uploads through the Next `/api` rewrite work for the 2.6 MB demo file; the proxy body limit for 50 MB files is still unverified.
- Browser pane: a click right after navigation can land before hydration and do nothing; re-find the button and click again.
- A bulk COPY into fresh tables leaves no planner statistics: the first trace after loading ran 112 s, the same query 0.4 s once stats existed. Tests always start empty, so they showed it (118 s); ANALYZE after load fixed both.
- `alembic downgrade -1` on the dev DB to "roundtrip" a migration that failed mid-upgrade dropped the previous revision (the DB was still at 0005): check `alembic current` first.
- Autogenerate orders new tables before the ALTERs on existing ones; a new composite FK to `ncrs(tenant_id, id)` needs the unique constraint added first, and the downgrade must drop the tables first.
- Ruff's `noqa` for a multi-line string goes on the string's last line, not inside it (a `#` inside SQL text is not a comment).
- After a reboot: Docker Desktop must be started, `make up` brings back Postgres/Redis/SeaweedFS, and psql isn't on PATH, so use `docker exec ruveqalabs-postgres-1 psql`. The old Ruveqa containers restart on their own (restart policy) and hold :8000.

## UI v2 · light-first rework (12 Dec)
- A fixed `z-index:-1` background sits under the body's own `bg-canvas`. Wrap the shell in `relative isolate` so the wash paints above the body fill.
- A server component can't read a value (`TABS`) exported from a `"use client"` module: it arrives as a client reference. Shared config goes in a plain module (`features/ncr/queue.ts`).
- `color-mix(in oklab, var(--token) N%, transparent)` doesn't trip the raw-colour lint (it matches `color(`, not `color-mix(`). It is the safe way to tint a token.

## Raise NCR · auto-extract rejects (13 Dec)
- In-house rejects are not customer escapes. Week 47 has 164 CRK-01 rejects: 154 on 21 Nov and 10 spread over 16–20 Nov. The outliers can widen the trace, so the list shows date and time for unticking. The "cracked" free text from the QC tablet is already matched to CRK-01 at import.
- `react-hooks/set-state-in-effect`: derive "loading" from a result keyed by the request (`rejects.key !== rejectsKey`) instead of setting it inside the effect.
- `make web-check` fails while another session's `next dev` holds stale `.next/dev/types`. Run `tsc` and lint on their own, or stop that dev server before building.

## 8D rest + AI (14 Dec)
- Claude Opus 5.5 rejects `tool_choice` `{type:"tool"}` / `"any"` with HTTP 400. Use `output_config.format` (json_schema), with `additionalProperties: false` on every object. Opus 5.5 effort defaults to medium, so set it explicitly. Thinking can't be disabled.
- Settings are `lru_cache`d. A new `.env` key needs a full API restart, not a reload.
- After a state change the workspace must drop `?step=` (`router.replace(pathname)`), or it stays on the old step.
- `test_migrations` keeps a hard-coded table list, so add new tables there. `test_import_validate` was already failing on main before this work (index 27: row 8801 vs 8802) and is not touched by it.
- For a smaller AI bill, the cheaper models are Sonnet 5.5 ($2/$10) and Haiku 5.5 ($0.10/$0.50). Opus 4.5 is dearer than Opus 5.5 ($5/$25 vs $4/$20) and deprecated (retires 22 Jan 2027). Models are set in `.env` (LLM_MODEL, LLM_MODEL_FAST).

## NCR and 8D experience (14 Dec)
- NCR-MNS-2026-003 is a demo copy of 002 set back to "Writing 8D" (made with SQL as superuser) to test the new screens. It is now with the approver.
- Haiku 5.5 read a sample complaint in about 3 s, with every field correct. The keep-quoted guard is what makes AI extraction safe to put in front of the QE.
- `read_page` shows some buttons without names (the step tracker, the paste toggle) even though they have visible text. Check this with a screen reader before calling it an accessibility bug.

## 8D for any plant, step 1 (17 Dec)
- Demo data hides assumptions: every fixture was a crack, in dashes, with tool changes recorded. Each new rule needs a fixture that isn't the demo plant.
- **Open trap for step 5:** Excel with US settings opening a day-first CSV turns `05/11` into a real date (May 11) and leaves `20/11` as text. A column that mixes real dates and typed dates is the sign. We don't detect it yet.
- The public cloudflared tunnel points at port 8010. Test unfinished work on another port with its own database, or it goes live.
- `expected_validation.json` is pinned in `checksums.txt`: change `generate.py`, the JSON and the checksum together.

## 8D for any plant, step 3 (17 Dec)
- Walking the empty plant in the browser found what types and tests did not: "0 pieces" for an uncounted lot, the same fact shown in two chips, and the invisible floor logo.
- Postgres JSONB does not keep key order. Never build a sentence from the order of `containment.locations`.
- Screenshots in a background tab can catch the entrance animation half-way. Check the text before calling a screen empty.
- For a browser test: throwaway database, ports 8020/3020, then drop it and remove the launch entries.

## 8D for any plant, step 4a (17 Dec)
- Making the zone a required argument let the type checker find the callers. A default would have hidden them.
- The old code was right in India by luck: India has one offset all year. Test time with Berlin and Chicago, not only with a fixed-offset zone.
- The staff ID mask for AI only knows the demo's ID format (`OP29`). At another plant, staff IDs would reach the AI provider. It is fixed in 4b, and must be before any real data.
- "Stored in the Mumbai region" is fixed text on the import screen. It has to come from the hosting set-up before a client outside India sees it (Elena's gate).

## 8D for any plant, step 4b (17 Dec)
- The first build updated rows to add limits, and the app role was refused. The refusal was the design working: read why a permission is missing before asking for it.
- Testing with a plant that has no settings at all found more than testing the demo plant with them.
- Known gap: after two codes are saved as one defect, no screen separates them again. A wrong merge needs a database fix until that is added.
- Going live needs a backup, migration 0014 and an API restart, in that order, before the new frontend.
- Run the demo data generator after changing any file it lists: GitHub compares checksums, the local tests do not. Step 4b went live with that check red for a few minutes.

## 8D for any plant, step 5 (17 Dec)
- The tests passed with one saved layout at a time. Loading four different files one after another found that the wrong layout could win. Test with several layouts, as a real plant has.
- Known gap: a tool-change list has no serial number, so only our own template can load one. Without it no tool range is suggested, and the screen says what the file lacked.
- Known gap: two-digit years aren't read. The error says so.
- Going live needs a backup, migration 0015 and an API restart, before the new frontend.
- The demo generator also lists stray files in `out/`. Delete copies there, or its checksum file changes.

## 8D for any plant, step 6 (18 Dec)
- The answer key, written from the planted events and not from the app, caught the mid-lot tool change ranking the wrong cause. The quantities were already right, so those tests alone would have passed.
- `ts` is when a lot ended. Shown as "range starts", it was eight hours late; the start is kept apart as `made_from`.
- Known gap: a lot split or joined between operations isn't followed (ADR-014 left it out). The lot number has to stay the same.
- Going live needs a backup, migration 0016 and an API restart, before the new frontend.

## 8D for any plant, step 7 (18 Dec)
- Opening the finished files found what the tests could not: column widths ignored by some viewers, oversized captions and a stray dash in empty headings.
- Word splits a field over several runs as soon as someone edits it. The filler has to join them first.
- Known gap: photos and imports live in object storage, and the database backup does not include them. Elena's gate needs a backup of both.
- Known gap: HEIC photos are refused. An iPhone sends JPEG from the browser, but a HEIC file copied to a laptop has to be converted.

## 8D for any plant, step 8 (18 Dec)
- `<details>` opened before the page's script loads never fires its toggle, so History waited for ever. Anything that loads on open has to check whether it is open already.
- Asking for a due date on an approved 8D looked harmless in code and silly on screen. Walk each new control through every status.
- Known gap: real delivery is not tested, only the conversation with the mail server. Send the first one to ourselves.
- Known gap: if the database fails right after an email goes out, that one email can repeat.

## SPC drift warnings, backend (20 Dec)
- A fake plant with an answer key found what unit tests did not: loading the tool-change file split one creep into three warnings.
- Known limit: a process that wanders a lot by itself still gives false warnings (38 of 60 quiet runs at a wander of 0.2 of the part spread, none at 0.1). Ingrid should judge this on real data before a pilot relies on it.
- Known gap: drift emails are tested against a fake mail server only. The first real one goes to ourselves.
- Known limit: parts without a machine in the file count as one machine per station.

## SPC drift warnings, screens (21 Dec)
- Walking the whole path in a browser (warning → NCR → trace) found a crash in an older module that no test covered: the trace's tool runs assumed every part names its tool.
- A copy of the web app for testing needs a real copy of `design-system`, not a link (Turbopack refuses files outside its root), and an empty `.next`.
- The demo plant's serial example (BRK220-…) refuses the drift plant's PH7- serials; a test copy has to clear it.

## SPC drift warnings, Kavya's walkthrough (21 Dec)
- An NCR raised from a drift warning gets its range from the trace, which looks for the nearest tool change on the machine. For a measurement the tool doesn't touch (press force vs. a screw bit) that is the wrong anchor; the drift's own start is the better one.
- A test API needs `SMTP_URL=log` to show the emails it would send; with it empty, nothing is sent or logged.
- The NCR is linked to its warning only after it is created (the raise flow marks the warning checked, then opens the NCR), so the trace must look the warning up each time, not at creation.
- 21 Dec 2026 · The plan's first rule for who may blame a supplier ("anyone who can raise an NCR") read fine and was wrong: the role matrix lets supervisors raise NCRs. A test that signs in as a supervisor caught it. Check a new permission against the matrix, not against the plan's wording.
- 21 Dec 2026 · The supplier answer key reads the plant xlsx files directly, so it shares no code with the app's counting; the app matched it on the first run (36,550 parts each, 164 PPM for SUP-N02).
- 22 Dec 2026 · Writing the "value nobody sets" rule found a flaw in our own fake data that nobody had planted. Write the rules before trusting the data.
- 22 Dec 2026 · Two sessions on one checkout: Next.js allows one dev server per folder, `localhost` cookies are shared across ports, and tests flush their Redis number. Use a mirrored copy, a `name.localhost` address, and your own database and Redis number.
- 23 Dec 2026 · A crawl as every role finds what a walk as one role can't: most problems only showed for people without a right.
- 23 Dec 2026 · Print the sentences a rule writes and read them. The numbers were right, but two changes claimed credit for the same 9 parts.
