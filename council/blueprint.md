# Ruveqalabs Business Blueprint

Version 1 · 7 Dec 2026 · Architect Council (Vikram, Ananya, Rehan, Elena, Meher), chaired for Swatantra (CEO).
Status: **council recommendation**. Items marked *decided* are approved by Swatantra; the rest wait for his call.
Every number is **sourced** (link in the member notes, `council/sessions/2026-12-07-blueprint.md`) or an **assumption** to test. There are no clients, pilots, LOIs or revenue today.

## 1. One-line pitch
> Ruveqalabs turns your plant's MES data into a cited, customer-ready 8D, so the root cause is proven, not guessed.

Fallback (once a pilot proves it): "From customer complaint to proven root cause in hours, not weeks."

## 2. The problem
- **Who:** the supplier quality engineer (QE) who writes the 8D on an OEM clock, and the quality head who signs it.
- **How often:** 8D is the default automotive response; IATF 16949 §10.2.3 requires documented problem solving (sourced, secondary). 8Ds per plant per month: **unknown, first interview question**.
- **Deadlines:** containment ~24 h, full 8D often ~10 business days, closure 30–60 days in contracts, 75–90 days in practice (sourced, vendor/forum, varies by OEM).
- **Cost:** cost of poor quality 15–20% of sales at many manufacturers (ASQ via ReliaMag/IISE, sourced). Hours per 8D: **assumption 25 h**, to measure.
- **Root-cause quality:** causes are often guessed ("operator error") because nobody had time to join the data.

## 3. Ideal customer profile (beachhead)
| Field | Choice |
|---|---|
| Industry | Indian **tier-2 auto-component suppliers**, IATF 16949 certified |
| Geography | **Pune cluster** (Chakan, Ranjangaon, Bhosari) first, Chennai second |
| Size | 1–3 plants, ~₹100–500 Cr revenue (assumption) |
| Systems | ERP (SAP B1 / Tally / Oracle), Excel, light or no MES → CSV/Excel upload fits |
| User / buyer / blockers | QE / quality head or plant head / promoter-MD (cost) and IT (data leaving the plant) |
| Trigger | OEM complaint with portal deadline, PPM or supplier-rating drop, IATF audit finding, chargeback |

Market: India holds **7,820 IATF 16949 certificates** (VDA QMC, sourced); auto-component turnover ₹7.6 lakh Cr in FY26 (ACMA, sourced). Bottom-up: 20% × 7,820 × ₹5 L ≈ **₹78 Cr/yr** (assumption) — enough for references and revenue, not a venture outcome alone; global is the long-term thesis.
Not now: tier-1 groups (9–18 month procurement), US/EU (after 3 Indian references), pharma (GxP).

## 4. Value and ROI
```
Annual value = (8Ds/yr × hours saved × loaded ₹/hr) + (repeat defects avoided × cost per event)
ROI = (value − price) / price
```
Worked example (all assumptions): 60 8Ds × 10 h × ₹800 = ₹4.8 L, plus 3 repeat defects × ₹2 L = ₹6 L → ₹10.8 L value on a ₹5 L price → ROI ~1.2×, payback ~6 months.
**Honest read:** time saved alone barely pays; the case rests on repeat defects avoided, so the pilot must measure it.

## 5. Product
- **Wedge:** the customer-complaint 8D — NCR → trace → good-vs-bad comparison → change timeline → cited root cause → approved 8D exported in the customer's template.
- **Why it sells:** every sentence cites a record, every number comes from tested code, AI never approves/closes/blocks, every action is audited. Competitors (Omnex Problem Solver.AI, Causelink, generic 8D generators) lead with paperwork, not proof from production data (sourced, to confirm).
- **Module ladder (validate with pilots):** 8D Copilot → CAPA effectiveness → Ask the MES (traceability) → Supplier scorecard / SCAR → SPC early warning → PFMEA gap finder → OEE. The 6 Dec build plan's order stays the default; pilot pull may reorder (see open decision O-3).
- **v1 scope (decided 7 Dec, D-001):** the "pilot cut" — see `council/decisions.md`.

## 6. Business model
| Item | India | US/EU (later) |
|---|---|---|
| Starter: 1 plant, ≤3 lines | ₹3–5 L/yr | $12–18k/yr |
| Plant: ≤10 lines | ₹6–10 L/yr | $20–35k/yr |
| Paid pilot: 6 weeks, 1 line, credited to year 1 | **₹1.5–2 L** | $5–8k |
| Data mapping (one-time service) | ₹50k–1.5 L | $3–8k |
| Expert 8D facilitation | ₹25–40k per case | — |

All prices are assumptions (benchmarks: 1factory $30–75/user/month, ETQ quote-only ~$25k/yr third-party estimate). Per plant, not per user, so plants invite everyone the 8D needs. Services stay under 30% of revenue.
Pilot success criteria: data loading on one line; ≥5 real 8Ds drafted with citations; ≥30% less QE time (assumption); quality head signs off on draft quality.
Unit economics (assumption): cost to serve ~₹1–1.3 L/yr per plant → ~75–80% software gross margin.

## 7. Go-to-market (first 10 clients)
1. List 50 IATF tier-2 plants in Pune from public sources only; remove anything linked to Swatantra's employer.
2. ROI calculator on ruveqalabs.com, one-page pilot offer, 15-minute recorded demo on the BRK-220 demo plant.
3. 12–15 discovery interviews (Jan): "walk me through your last 3 8Ds" — 8Ds/month, hours per 8D, data sources, deadlines, would you pay ₹1.5 L for a pilot.
4. Concierge pilot: rerun one closed, anonymised 8D and compare time and cause.
5. Target **2 pilot LOIs by end of Feb 2027** → case studies → references.
6. Partners later: MES system integrators and quality consultancies; founder posts weekly on LinkedIn.

## 8. Competition and edge
| Alternative | Reality | Our edge |
|---|---|---|
| Excel/Word 8D templates | The real incumbent, free | Drafted from data, cited, fast |
| Consultant writes the 8D | Repeat defects persist | Evidence and history kept in the plant |
| QMS suites (ETQ, Intellect, Qualityze, Omnex) | Store an 8D; quote-based, heavy | We do the analysis; sit beside a QMS |
| AI-quality startups (Axion, EthonAI, Edmund, Rotomate, LineWise) | Funded, US/EU, maintenance or yield | None found on 8D for Indian tier-2; any could add it |

## 9. Enterprise readiness (Elena)
**Now (before the first pilot, mostly writing, no certificates):** legal entity; lawyer-reviewed pilot agreement + DPA; ADR-003/005/008/010/011 written; MFA, encrypted backups with a tested restore, deletion/export at pilot end; trust page + pre-filled questionnaire; LLM via a provider in the India region with no retention and no training on client data; pseudonymise employee IDs before any LLM call; never put pilot data in Neon (waitlist only, US East) and say "client production data stays in India", not "all data".
**Next (~10 clients):** ISO/IEC 27001 (₹2.5–6 L, sourced), cyber insurance, SSO, pen test, measured SLA, DPDP readiness before **13 May 2027** (DPDP Rules phase-in, sourced).
**Later:** SOC 2 if US buyers; TISAX only if a client requires it; GDPR transfer terms for EU plants.

## 10. Company plan (Meher)
| Stage | Trigger | Focus |
|---|---|---|
| 0 Side project | now | v1 for any plant by 8 Jan, ready for real data 22 Jan, **employment-contract check**, trademark search, LinkedIn |
| 1 Pvt Ltd | contract check clear **and** (first serious pilot talk or v1 demo-ready) | entity, bank, founder→company IP assignment, DPIIT, trademark (Class 9 + 42), voluntary GST via CA |
| 2 Pilots and services | first paid pilot | delivery, case study |
| 3 Full-time | founder sets the numbers, e.g. 2 paid pilots or 1 annual contract **and** ≥12 months runway | sales, co-founder or first hire |
| 4 Funded growth | repeatable sales (3+ annual contracts) | team, partners, modules |

Team: the biggest gap is a **manufacturing-quality advisor** (10+ years IATF/8D, ideally an ex-quality head); co-founder decision in Q3 2027 (commercial or quality, not another engineer). Funding: self + paid pilots; Startup India Seed Fund may be closed to new applications (one source, unconfirmed).
Costs (sourced, confirm with a CA): Pvt Ltd ₹7–25k; trademark ₹4,500 per class at the startup rate; DPIIT free.

## 11. 12-month roadmap
| Quarter | Product | Clients | Company |
|---|---|---|---|
| Q1 (Dec–Feb) | 8D v1 for any plant (8 Jan), pilot cut; evals gate every prompt change | 50-plant list, 15 interviews, 2 pilot LOIs | contract check, trademark search, advisor found |
| Q2 (Mar–May) | first pilot on real exports; mapping templates; Traceability Q&A; read-only connector for the pilot's MES | first paid pilot | Pvt Ltd, IP assignment, DPIIT, trademark filed |
| Q3 (Jun–Aug) | staging + Terraform, SSO, Langfuse back; second module (by pilot pull) | 2 pilots delivered with measured results, first case study | incubator applications, co-founder decision |
| Q4 (Sep–Nov) | connector SDK, security evidence pack toward ISO 27001 | first annual contract | full-time trigger review, SI partner talks |

## 12. Scorecard (monthly)
1. Discovery calls held
2. Plants in active conversation
3. Paid pilots signed; pilot → annual conversion
4. Revenue collected (₹)
5. Hours from NCR to approved root cause vs the plant's last 3 comparable 8Ds (north star)
6. AI sentence acceptance rate and citations opened
7. Founder runway (months)

## 13. Top risks and the cheapest test
| Risk / assumption | Cheapest test |
|---|---|
| Employment contract claims Ruveqalabs IP | Read it this week; 1-hour lawyer review if unclear |
| Plants won't release MES exports | Ask in every discovery call; Elena's trust pack ready before the first demo |
| Real data too messy for traceability | One anonymised export before slice 2 hardening; concierge rerun of a closed 8D |
| AI drafts not trusted | 30-case eval set gates releases; target root cause in top 3 on ≥8 of 10 replays |
| Tier-2 won't pay ₹1.5–2 L for a pilot | Ask the price question in 15 interviews |
| Founder bandwidth | WIP = 1; plan at 18 h/week after 8 Jan |
| A funded startup adds 8D | Speed to 3 Indian references; stay close to the 8D workflow |

## Where the council disagreed
- **Scope vs spec:** Vikram and Ananya wanted the v1 cut; the spec said build all of it. *Decided:* pilot cut (D-001).
- **Entity timing:** Elena wants a contracting entity before any pilot; Meher wants to register only on a trigger. Chair: compatible — the trigger is "first serious pilot talk", so incorporate in Q1/Q2 before an invoice.
- **Langfuse:** Elena wanted it self-hosted in Mumbai; Vikram wanted it deferred. *Decided:* deferred; traces in Postgres `llm_calls` (also keeps data in India).
- **Module order:** Ananya puts CAPA and Supplier before SPC; the 6 Dec build plan puts Traceability then SPC. Chair: keep the 6 Dec order as default and let two pilot requests move a module (open O-3).
- **Sell before solid?** Rehan wants discovery and LOIs now; Vikram warns one bad draft kills a reference. Chair: talk and sign LOIs now, start pilots only after Gate 4.
