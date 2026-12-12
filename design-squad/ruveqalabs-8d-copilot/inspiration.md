# Best-Of Board — UX lenses (Maya: best UX · Arjun: interaction patterns)

Hunt time-boxed to 4 searches this round (flows only). Patterns, never copies.

## References

| # | Product / source | What is great (specific) | Helps our screen | Score /5 |
|---|---|---|---|---|
| 1 | Perplexity citations (teardown: aiuxplayground.com/teardowns/perplexity/citations) | Inline source chips with a +N count sit on the claim; clicking the source count opens a right panel listing every source without leaving the answer; "Wrong sources" feedback | S11 8D editor, S14 Ask the MES | 5 |
| 2 | AI citations guide (aiuxplayground.com/guides/how-to-design-ai-citations) | Inline chips answer "where did this sentence come from?", a sources panel answers "what did the system use overall?" — most grounded products need both | S11 citation chip + evidence drawer | 5 |
| 3 | Telerik Citation component (telerik.com/design-system/docs/components/citation) | Chip stays attached to the claim; source preview opens in a popover so the reader keeps context; single vs multi-source variants | S11, S12 | 4 |
| 4 | Cloudscape Gen-AI "Progressive steps" (cloudscape.design/gen-ai/patterns/progressive-steps) | Each step of a long AI job shows its own status, with optional sub-steps | S10 agent progress | 5 |
| 5 | SaaSFrame Agent Progress guide (saasframe.io/patterns/agent-progress) | Status, duration and outcome per step; failed steps visible without expanding; report what the agent could not do | S10, S11 "insufficient evidence" | 5 |
| 6 | Accessible agent task timeline (dev.to/babycat) | Two layers: a current-state summary + a durable event history; user can leave and come back after reload | S10 (job survives navigation) | 4 |
| 7 | CSVBox import UX (blog.csvbox.io/spreadsheet-import-ux) | Upload → auto-suggested mapping with saveable presets → row-level validation; downloadable template | S06 import wizard | 4 |
| 8 | CSVBox validation (blog.csvbox.io/csv-errors-nontechnical) | Mapping must be confirmed before validation; inline row errors over bulk dumps; both in-UI fix and downloadable error report | S06 validate step | 4 |
| 9 | Dromo mapping practices (dromo.io/blog/data-mapping-best-practices-csv-imports) | Remember and reuse successful mappings | S06 mapping templates | 4 |
| 10 | Microsoft AI cheat-code "Output staging" (microsoft.github.io/ai-cheatcode/interactive/issue-005) | Draft lands in staging; reviewer compares output with source side by side; three outcomes Approve / Edit-then-approve / Reject, all audited; rejection always carries feedback | S11, S12 | 5 |
| 11 | Zoho agent inbox on approvals (zoho.com/agentinbox) | Context-free approve/reject buttons produce rubber-stamping; give the approver the evidence in the same view | S12 review | 4 |

## Steal list (per screen)

- **S06 Import wizard:** CSVBox 4-step stepper (Upload → Map → Validate → Confirm) + Dromo "reuse mapping" (auto-apply a saved template, show "Template: Line 3 export v2 applied") + inline row errors with a downloadable error list.
- **S10 Investigation:** Cloudscape progressive steps for the five analysis steps; SaaSFrame "failed step visible without expanding"; babycat "leave and come back" (job keeps running; NCR list shows a live chip).
- **S11 8D editor:** Perplexity/ChatGPT chip-on-claim + right evidence drawer (both, per the citations guide); Telerik popover preview on hover, drawer on click; "Insufficient evidence" listed as gaps, never hidden.
- **S12 Review:** MS output-staging side-by-side (8D left, evidence right); outcomes Approve / Return-with-comment; return requires a comment (feedback loop).
- **S14 Ask the MES:** answer sentence + record table + "How was this answered?" disclosure; source chips on the answer like S11.

## Avoid list
- Spinners with no step names for jobs longer than ~10 s.
- Footnote-only citations at the bottom of a long 8D (the eye is on the sentence).
- Approve buttons without the evidence on screen (rubber-stamping).
- Bulk error dumps after import with no row numbers.

---

# Round 4 Best-Of Board · dashboard rework (8 Dec 2026)

Time-boxed: run solo by the Director from the squad's reference library (no new live browsing this round). Patterns, never copies.

| # | Pattern (source) | What is great | Our screen |
|---|---|---|---|
| 1 | Pipeline / step dots on list rows (CI run lists such as GitHub Actions, Vercel deployments) | Each row shows its stage as a row of tiny segments: you read the stage of 20 items without opening one | NCR list rows, Home queue |
| 2 | Saved views as tabs with counts (Linear, Height) | "My issues / Active / Backlog" tabs: the list opens already filtered to what matters to me | NCR list |
| 3 | Peek panel (Linear issue peek, Attio record side panel) | Click a row → a side panel with the summary and the next action; Esc closes; J/K moves; no page load | NCR list |
| 4 | Single "Up next" focus card (Superhuman, Things "Today") | One item is the hero with its one action; the rest is a quiet queue | Home |
| 5 | Pipeline funnel as navigation (Stripe, HubSpot deal stages) | Counts per stage in one connected strip, each stage a filter link; replaces vanity KPIs | Home |
| 6 | Deadline as a countdown, not a date (Linear cycles, support SLAs in Zendesk/Front) | "2 days left" reads faster than "10 Dec"; colour only when at risk | list, Home, workspace header |
| 7 | Sticky action bar (Stripe checkout settings, Notion AI) | The step's single primary action lives in a bar pinned at the bottom of the work area, with the reason when it's disabled | Workspace |
| 8 | Document outline with completion dots (Notion TOC, Google Docs outline) | D1–D8 as a left outline; each dot shows written / AI draft / empty | Write 8D |

## Steal list
- **Home:** 4 + 5 + 6 → stage strip with counts on top, one "Up next" hero card, quiet queue, side column for Running now / Data health.
- **NCR list:** 1 + 2 + 3 + 6 → saved-view tabs, rows with a 5-segment Stage track and a due countdown, peek panel.
- **Workspace:** 6 + 7 → header with due countdown; large stage track as the step nav; sticky action bar; AI summary line at the top of the step.
- **Write 8D:** 8 → D1–D8 outline with status dots; citations stay chips on the claim (round 1).

## Visual direction: "Calm track"
Fewer bordered boxes; surfaces separated by space and one hairline. Stage track = the signature element, the same shape on Home, list, peek and workspace, so the 8D journey becomes the product's visual identity. Cobalt only for the current stage and the one primary; iris only for AI. Mono for ids and numbers, tabular.

## Avoid
- KPI tiles with no destination. Status chips as the only progress signal. Tables wider than the eye can scan (more than 7 columns). Two primaries in one view.
