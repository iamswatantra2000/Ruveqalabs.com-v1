# Founder's Arena: learnings

- 12 Dec 2026: The team plugins (MES, Business, Council, Content, Design Squad, Dev Squad) are synced from claude.ai into Application Support, so local edits there don't last. Repo-level rosters plus a project skill are the durable way to change who is on a team.
- 12 Dec 2026: Name collisions built up across separately made teams (two Rohans, Nishas, Kabirs, Arjuns, Ananyas, Vikrams). Check the Arena roster before naming any new agent.
- 13 Dec 2026: "Log in with the employee ID" hides a security trap: the badge number is public on every record. Ask "is this value printed anywhere?" before making any identifier a credential.
- 13 Dec 2026: A credential that names nobody when wrong can't lock an account; rate-limit where it comes from (IP) instead. Starlette's TestClient reports "testclient" as the host, so per-IP tests need `client=("10.x.x.x", port)`.
- 13 Dec 2026: Signal's brand gradient tokens are marked marketing only; "match the landing page" in the app means glows, glass, type and shape, not the brand gradient.
