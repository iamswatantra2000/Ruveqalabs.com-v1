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
