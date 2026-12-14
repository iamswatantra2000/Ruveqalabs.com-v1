# Brief: Quality Intelligence dashboard (rethink)

**Date:** 2026-12-14 · **Chair:** Maya · **Team:** Maya (UX), Leo (UI), Zara (components)
**Prototype:** `design-squad/quality-intelligence-dashboard/prototype/index.html`

## His thoughts (as written)
> rethink more about the Dashboard of quality intelligence. we will keep it light and dark. we
> will use some gradient but very little. think more to improve this dashboard now and came up
> with some designs

## What we understood
- "Dashboard of Quality Intelligence" = the `/quality` screen (portal flow: sign-in →
  `/dashboard` → **`/quality`** → tools). Today it is a **menu**: one large tile (NCRs and 8D),
  one "Coming next" list. It holds no intelligence at all: the person has to open the 8D app to
  learn whether anything is wrong.
- "Light and dark" → both themes from Signal semantic tokens only, light first (app rule).
- "Some gradient but very little" → one gradient budget per screen: the faint canvas wash at
  the top, plus the Signal draft-then-decide tint on the single AI card. No gradient buttons,
  no gradient icons, no gradient text.

## Product
- Who opens it: the QE (several times a shift) and the Quality head (start of shift, before
  the daily quality meeting). Laptop 1440×900 and tablet 1024×768. No phones.
- Job: **"In 10 seconds, tell me if my plant is OK, what is at risk, and where I go next."**
- Today's gap: answer needs 2 clicks and a mental sum over the NCR list.

## Scope
- Must: the `/quality` screen rethought, light + dark, with states (normal, all clear,
  loading, data stale, no access).
- Three directions so Swatantra can pick: **A Briefing**, **B Line view**, **C One focus**.
- Out of scope: the 8D app's own `/home`, new backend metrics (we list the ones needed), floor
  mode.

## Rules we hold
- One question per screen, one primary action (Von Restorff), max ~5 groups (Hick).
- Status colours only for quality status; iris only for the AI card.
- Every AI sentence carries an "AI draft" chip and citation chips; confidence as bars + word.
- 44–48 px targets (tablet, Fitts). Numbers tabular; IDs mono.
- Real-looking data: BRK-220 case (NCR-MNS-2026-014, Line 3, ST20 press, die T-42, 1,246
  suspect, 529 above 195 kN USL). Roles, never names.

## Definition of Done
- [x] Merged hunt with a steal list (`inspiration.md`)
- [x] 3 directions hi-fi at 1440 wide, each in light and dark, in one clickable prototype
- [x] States for the recommended direction: all clear, loading, stale data, no access
- [x] Crit scored against the rubric; anything < 4 fixed or listed
- [x] Decisions + learnings logged; metrics the backend needs listed for Aman/Sara

## Build (14 Dec 2026): Swatantra picked A · Briefing

**Done when** `/quality` shows, from real data only:
- the headline sentence, worked out from the numbers (risk / all clear / no access);
- the pulse strip: open NCRs with an 8-week "raised" sparkline, suspect parts still to sort,
  median days to close an 8D (last 90 days), customer complaints in 30 days;
- "Needs you": the top 3 from the same queue rules as the 8D home, with one action each;
- data freshness from `/imports/health`, with a stale banner after 24 h;
- the tools row (NCRs and 8D, plus a quiet "Coming next");
- the dotted wash, light and dark, a loading skeleton, and no-access handling.

**Thinnest slice:** one read-only endpoint, `GET /ncrs/pulse` (ncr module, inside
`tenant_transaction`, plant-scoped like the list). No AI pattern card yet: the pattern finder
does not exist, and Signal forbids an AI claim without a source. Its slot holds a quiet
"Patterns · coming next" card until then.
