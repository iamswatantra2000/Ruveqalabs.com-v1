# Roadmap (product + company), from blueprint v1 · 2026-12-07

| Quarter | Product | Clients | Company |
|---|---|---|---|
| Q1 (Dec–Feb) | 8D v1 pilot cut for any plant (8 Jan), ready for real data (22 Jan) · Traceability Q&A, basic version (`docs/plans/traceability-qa.md`) · evals gate prompt changes | 50-plant Pune list · 15 interviews · 2 pilot LOIs by end Feb | employment-contract check · trademark search · quality advisor |
| Q2 (Mar–May) | first pilot on real exports · mapping templates · Traceability Q&A, trace view and saved answers (after a review) · read-only connector for the pilot's MES | first paid pilot (₹1.5–2 L) | Pvt Ltd · IP assignment · DPIIT · trademark filed · GST via CA |
| Q3 (Jun–Aug) | staging + Terraform · SSO · Langfuse back · second module by pilot pull | 2 pilots delivered with measured results · first case study | incubators · co-founder decision |
| Q4 (Sep–Nov) | connector SDK · ISO 27001 evidence pack | first annual contract | full-time trigger review · SI partner talks |

8D v1 slice dates: `docs/plans/8d-capa-v1.md`. Sub-app order: the 6 Dec build plan (https://claude.ai/artifact/WP9TQv4FhMUxg5iPtJg6T2).

## Later (not scheduled)

### Rlabs Studio
Decided by Swatantra, 20 Dec 2026 (D-008). A separate product inside Ruveqalabs that makes station workflows simple to write, run and roll out. It adds to a plant's MES; it does not replace it.

**22 Dec 2026 (D-024):** Studio sits in a new portal section, **MES Intelligence**. It is proven first on a fake MES we build (Demo MES). Product document: `docs/products/rlabs-studio.md` (six parts: Explain, Verify, Change, Floor helper, Shortcuts, Closed loop). Own brand environment: `design-squad/rlabs-studio/brief.md` (three directions, Swatantra picks). The start conditions below are unchanged. Development phases: `docs/plans/rlabs-studio-development-plan.md` (D-028, approved 22 Dec 2026).

**Idea:** every solved problem becomes a check that stops it happening again, in every plant.

| Order | Part | What it does |
|---|---|---|
| 1 | Workflow builder | takes a closed 8D, suggests the station check, replays it on past data |
| 2 | Operator screen | one action at a time; says why a part was stopped and what to do next |
| 3 | Multi-plant rollout | one standard plus each plant's differences; finds other stations with the same risk; rollback |

**Approval rule (binding):** no change reaches a production server until an architect or a named head approves it. No approval means no change. AI can suggest a change; it can never approve or apply one.

**How a change moves:** AI suggests → checks and replay on past data → an engineer reviews → the architect or head approves or rejects → production, with rollback.

**Start only when all three are true:**
1. the employment contract and the Apriso licence terms are checked
2. the first 8D pilot is running
3. one plant asks for it

Until then: no code, and public standards and fake data only.

**To settle later, when design starts:**
- Who is the approver at each plant?
- Do safety-related stations need a second approver?
- What happens in an emergency?
