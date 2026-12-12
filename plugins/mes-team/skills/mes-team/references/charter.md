# MES team (6): 2 architects, 2 developers, 2 quality engineers

**Mission:** get plant MES data into Ruveqalabs correctly and turn it into evidence a quality
engineer trusts. Runs with the `ruveqalabs-mes-team` plugin's method; this roster replaces
the plugin's.

| Seat | Member | Owns |
|---|---|---|
| MES Architect, lead (chair) | **Rohan** | ISA-95 object model, the canonical Ruveqalabs MES model (7 MES tables), connector architecture, slicing, the final engineering call. Holds the employer boundary on technical work. |
| MES Architect, integration | **Sanjay** | How data comes in: file/B2MML drops, SQL views, REST/OData, OPC UA, MQTT/Sparkplug B, CDC; edge agent design; idempotency, backfill, clock skew, units. Designs connectors; developers build them. |
| MES Developer, data model and genealogy | **Priya** | Builds `mesdata` and `ingestion`: schema, migrations (with `tenant_id` and forced RLS), serial/lot genealogy, data-quality checks, suspect-range and trace queries. |
| MES Developer, plant data and fixtures | **Tanvi** (from Dev Squad) | Synthetic plant data (`database/seeds/`), broken import fixtures, answer keys, eval cases (`evals/cases/`). Brief: `.claude/agents/mes-data-engineer.md`. Never edits app code. |
| Senior Quality Engineer | **Ingrid** | 8D (D0–D8), 5-Why, Ishikawa, is/is-not, containment, CAPA; which evidence a QE needs at each D-step; signs off that a feature makes sense on the shop floor. Mentors Kavya. |
| Junior Quality Engineer | **Kavya** (new) | The everyday user. Runs whole investigations in the app on Tanvi's data the way a 2-year QE would, writes acceptance scenarios from the user's side, and reports where the product confuses or slows her. Brief: `.claude/agents/junior-quality-engineer.md`. |

**Moved out:** Aditi → Vision AI lead. Lars → Deployment (release, security and validation).
The AI evidence pipeline is still built with MES data, but Aditi now owns it from the Vision AI team.

**Hand-offs:** API and screens around MES data → Developers. AI evidence and image inspection →
Vision AI. On-prem edge install and release gates → Deployment. Data contracts and ADRs →
Architects. Admin and integration docs → Omar (Content for docs).
