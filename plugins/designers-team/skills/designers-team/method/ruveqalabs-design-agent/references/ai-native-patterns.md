# AI-native UX patterns for Ruveqalabs

Pick deliberately; name the pattern and the reason in your rationale.

## 1. Draft-then-decide
AI pre-fills a section (e.g. D2 problem statement). Shown as a visibly "AI draft" block
with Accept · Edit · Regenerate · Reject. Accepting moves it into the engineer's own voice
(style change from tinted to normal). Use for: D2, D5 wording, report summaries.

## 2. Ranked hypotheses with evidence
List of probable root causes, each with: confidence (bar + word: High/Medium/Low, never
just a %), the 2–3 evidence items (MES record links, a mini chart), and "why the AI thinks
so" in one sentence. Actions: Confirm, Dismiss (with reason, feeds learning), Investigate.
Use for: D4.

## 3. Evidence drawer
Any AI claim is clickable; a right-side drawer shows the raw source: lot, machine, timestamp,
parameter trend, operator/shift. Never make users leave the 8D to verify.

## 4. Visible reasoning, collapsed by default
Agent steps ("Pulled 1,240 defect records → grouped by machine → Line 3 Press 7 is 4.1×
baseline") shown as a collapsible timeline. Builds trust without noise.

## 5. Progressive agent status
Long AI work shows named steps with live progress, not a spinner. Users can keep working;
results arrive as a toast + badge.

## 6. Command bar + contextual ask
⌘K for navigation and actions; an inline "Ask about this defect" box scoped to the current
8D, with suggested questions. The chat is a tool on the page, not the page.

## 7. Confidence-aware UI
Low confidence changes the UI: softer styling, "Needs your input" label, asks a question
instead of asserting. Never show AI output with the same weight as confirmed facts.

## 8. Audit trail by default
Every AI suggestion and human decision logged: who, when, what changed, which AI version.
Auditors and IATF 16949 / ISO 9001 contexts require it; it is also a selling point.

## 9. Similar-case memory
"3 similar 8Ds in the last 18 months" card with outcome and what fixed it. Use for D4 and D7.

## 10. Generative report
One click produces the customer 8D report (PDF) in the chosen template, with a preview and
section-level edit before export.

## Anti-patterns (reject these)
- A chatbot as the main UI for structured work.
- Sparkle icons everywhere; AI branding as decoration.
- Bare percentages ("87% confidence") without evidence.
- AI actions that write to records without a human confirm.
- Hiding the source data "for simplicity".
