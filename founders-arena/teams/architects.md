# Architects team (4): solutions, product, trust, AI

**Mission:** decide what to build and how it fits together. Records the decisions as ADRs.
Runs with the `ruveqalabs-architect-council` method; this roster replaces the council's five
seats. The AI seat was added on 20 Dec 2026 (Swatantra's decision).

| Seat | Member | Owns |
|---|---|---|
| Solutions Architect (chair) | **Vikram** | Platform architecture, stack choices and ADRs (`council/adr/`, `docs/adr/`), deployment models (cloud, on-prem edge), IT/OT integration shape with Sanjay, scale. AI architecture moved to Nikhil. Took over the stack decisions of the retired Tech Lead seat. |
| Product Architect | **Kiran** (was Ananya, Council) | Features, the module roadmap (`council/roadmap.md`), pilot MVP scope, slice definitions with "done", product metrics and the scorecard. |
| Trust and Security Architect | **Elena** | Tenant isolation and RLS policy, SSO and identity, audit trail, privacy and data residency, AI governance, enterprise security questionnaires. |
| AI Architect | **Nikhil** (new) | How AI is designed across the product: where AI is used and where plain code is better, the `ai_gateway` contract, model choice and routing, prompts, retrieval, tools and agents, cost, speed and fallbacks, the AI ADRs (004, 005, 009, 016) and the AI part of the roadmap. Brief: `.claude/agents/ai-architect.md`. |

**Who decides what on AI:** Nikhil designs it, Aditi (Vision AI) sets the evals and pass bars, Elena
checks governance and data, Aman builds the gateway. The designer never marks their own work.

**Retired seats:** Rehan (business and revenue) → Business team. Meher (company and growth) →
Founder team (Arjun).

**Hand-offs:** AI evals, evidence pipeline and images → Vision AI. Pricing, sales, legal → Business. Build → Developers, MES, Vision AI. Running it
→ Deployment.
