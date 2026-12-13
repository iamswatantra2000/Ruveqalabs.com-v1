# Founder's Arena: learnings

- 12 Dec 2026: The team plugins (MES, Business, Council, Content, Design Squad, Dev Squad) are synced from claude.ai into Application Support, so local edits there don't last. Repo-level rosters plus a project skill are the durable way to change who is on a team.
- 12 Dec 2026: Name collisions built up across separately made teams (two Rohans, Nishas, Kabirs, Arjuns, Ananyas, Vikrams). Check the Arena roster before naming any new agent.
- 13 Dec 2026: "Log in with the employee ID" hides a security trap: the badge number is public on every record. Ask "is this value printed anywhere?" before making any identifier a credential.
- 13 Dec 2026: A credential that names nobody when wrong can't lock an account; rate-limit where it comes from (IP) instead. Starlette's TestClient reports "testclient" as the host, so per-IP tests need `client=("10.x.x.x", port)`.
- 13 Dec 2026: Signal's brand gradient tokens are marked marketing only; "match the landing page" in the app means glows, glass, type and shape, not the brand gradient.
- 13 Dec 2026: The import API already validated on upload and loaded on a second call, so moving it into the NCR flow needed no backend work. Check the API's shape before planning a backend change for a UX ask.
- 13 Dec 2026: Restoring a form from sessionStorage in an effect trips the react-hooks/set-state-in-effect rule; render the form after hydration (useHydrated) and read storage in a lazy useState instead.
- 13 Dec 2026: A planted lot that overlaps the defect window must be split by the returned parts, or the "shortest run" rule picks the lot. Assert it in the generator (returned parts span the coil and nut changes) rather than hoping.
- 13 Dec 2026: The trace's from/to are the run's own times (ST10 pass time for ST10, nut time for nut lots), not the ST20 serial time; answer keys must use the same clock or they miss by seconds.
