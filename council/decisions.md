# Council decisions (append only)

## D-001 8D / CAPA v1 scope for Gate 4 — 2026-12-07
**Decision (by Swatantra):** adopt the "pilot cut" for the 8D / CAPA Copilot v1.
**Council recommendation:** pilot cut (agreed by Vikram and Ananya; Elena's controls kept; Rehan and Meher neutral).
**Options considered:** A pilot cut | B spec tab 13 as approved (staging + prod, LangGraph, Langfuse, past cases, full verify loop) | C middle path (keep LangGraph and past cases, drop staging and Langfuse)
**What changes from spec tab 13:**
- One environment in AWS Mumbai (managed Postgres, containers); staging and Terraform move to Q3 2027.
- AI runs as a plain Python pipeline behind `ai_gateway`; LangGraph deferred (ADR-004 to be superseded).
- Langfuse deferred; every LLM call is traced to the Postgres `llm_calls` table that the eval runner reads (ADR-009 to be superseded).
- "Similar past 8Ds" retrieval cut from v1; offered to pilots as a services import of 10–20 closed 8Ds.
- D6–D8 verification loop cut: CAPA is a task list with owners and due dates; the quality head closes.
- Added: export of the 8D to the customer's template (Word / PDF).
- Kept: forced RLS, audit, numbers from code, cited drafts, citation check, 30-case eval set, approval with no self-approval, basic Ask the MES (last slice; may slip after Gate 4 without blocking it).
**Why:**
- A part-time founder can't build 16 modules, two environments and two extra frameworks in 30 days and still sell.
- A pilot needs three things: load the export, trust the cited draft, pass IT review. None needs staging, graph orchestration or a trace product.
- Changing now is cheap: ADR-004 to 011 are empty and the backend is ~1,470 lines.
**Risks and what would change our mind:** a pilot that requires a staging environment or on-prem; drafts that need multi-step agent loops to reach the eval target.
**Next actions:** update ADR-004/009/010/011 and note D-001 on spec tab 13 → Swatantra → 13 Dec · re-cut slice plan → Chair → 7 Dec (done: `docs/plans/8d-capa-v1.md`).
