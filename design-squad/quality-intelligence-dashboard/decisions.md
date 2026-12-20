# Decisions · Quality Intelligence dashboard (14 Dec 2026)

1. **`/quality` becomes a dashboard, not a menu.** Why: today it answers "which tool?" while the
   person's question is "is my plant OK?". The tool launcher moves to one quiet row at the bottom.
2. **Recommend A · Briefing.** Why: it answers status, risk and next step on one screen with five
   groups. B (Line view) suits a Quality head who thinks in lines; C (One focus) is the calmest but
   hides everything except one NCR, which breaks down when two risks are equal.
3. **Gradient budget = 2.** A dotted gradient (18 px accent dot grid fading from the top-left,
   Swatantra's call mid-build) and Signal's AI draft tint. Why: "some gradient but very little";
   no gradient buttons, tiles or text.
4. **Solid cards, not glass.** Why: numbers need a stable tone to read; glass under the dot wash
   would shimmer.
5. **KPI values in Funnel Display, not Bitcount.** Why: Bitcount's double stroke made "529" read
   as struck through at 28 px.
6. **One primary per view.** In C the header's "Open NCRs and 8D" drops to ghost so "Continue
   containment" is the only primary.
7. **Needs-you capped at 3 rows**, rail colour = chip tone. Why: Hick; the rest is one click away.
8. **B drops the "Last NCR" column.** Why: the top-defect column was truncating; fewer columns, calmer.
9. **Figma file has its own copy of Signal's semantic colours** as a Light/Dark variable collection
   (values copied unchanged). Why: the new file had no library; Signal itself is not edited.

## Build (14 Dec)
10. **Numbers come from one new read-only endpoint, `GET /ncrs/pulse`**, inside `tenant_transaction`,
    scoped to the caller's plants. Why: the four KPIs are counts over NCR data the ncr module owns;
    no new table, no cross-module import.
11. **No AI pattern card yet; a quiet "Patterns · Coming next" note sits in its place.** Why: Signal
    forbids an AI claim without its evidence, and the pattern finder isn't built.
12. **"Ask the MES" button left out.** Why: Traceability Q&A isn't built; a button that goes nowhere
    breaks "nothing that can't be opened looks like it can". One primary action remains.
13. **KPIs say "Suspect parts to sort", not "not contained".** Why: the data holds open sort-task
    parts, not a containment verdict; the label says exactly what is counted.
14. **Background: a dotted field with one light sweep on first load, then still.** Why: a factory
    screen sits open all shift; anything that keeps moving pulls the eye from the work. The stage
    lives in the layout, so moving between portal pages never replays it.
15. **Motion is "arrive once": sections rise in turn, numbers count up (700 ms), trend bars grow.**
    Server renders final values, so it reads right with no JS and screen readers get the real number.
16. **Screen transitions use React `<ViewTransition>` (no library).** Forward (deeper) slides left,
    back slides right, the top bar stays put, and "Quality Intelligence" morphs from the dashboard
    tile into the breadcrumb. Why: direction says where you are in dashboard → Quality → tool.
17. **Reduced motion: no rise, sweep, count or bar growth; page changes become a 120 ms fade.**
18. **The header button always sits on the right** (Swatantra, 14 Dec). The header never wraps;
    the headline takes the room left and wraps itself, with `text-wrap: balance` so no single
    word is left on its own line. Checked at 768, 1024, 1280 and 1440 px.
19. **Breathing room** (Swatantra: "keep it breathable and comfortable"): 40 px between sections,
    roomier KPI cells (24/28 px) and rows (80 px tall). Each Needs-you row shows only the number
    and age, with no status chip, because the rail colour and the button verb already say it. Why: the full meta and
    the chip were truncating into noise at laptop widths.

## The 8D flow redesign (15 Dec, Figma page "8D flow · all steps", approved and built 15 Dec)

20. **Every step opens with one sentence and one primary button on the right**, as on `/quality`.
    The step's main action moves from a bottom bar to the header. Why: same place on every screen.
21. **Write 8D shows one section at a time**, with the section list beside it. Why: eight stacked
    editors is the longest page in the app; the list still shows what is left.
22. **Approve opens on "8D at a glance"**; full sections are one click away. Why: the approver needs
    the story and its evidence first.
23. **Return, adjust range and record a result reuse the same header and cards**, no dialogs.
24. **Needs new backend work if approved:** the ranking progress list (S8). Ranking is one request
    today, so the first build shows a plain "Comparing the parts" state instead.
25. **The 8D app uses the hub's bar and a breadcrumb; the left rail and top bar are removed.** Why: one
    shell from sign-in to closed NCR. Docs moved into the bar, Imports stays on the freshness card, and
    the ⌘K box is gone because the NCR list has its own search.
26. **Each step owns its headline and its buttons** (`StepPage`), instead of a shared workspace header.
    Why: only the step knows what is left to do.
27. **Not found is its own page**, separate from "we couldn't load this page". Why: "check your
    connection" is wrong advice for a mistyped link.

## Step bar redesign (16 Dec, Figma pages "Step bar · redesign" and "Step bar · round 2"; not approved yet)

28. **Round 1 (Track, Path, One line) was rejected by Swatantra.** Why it likely missed: all three were
    ordinary steppers with nicer styling.
29. **Round 2: each step shows what it found, not only its name** (Live line, Island, Scoreboard). Why:
    a step bar that carries real facts earns its space. Live line is the recommendation: one continuous
    piece, no box, every step named. Build only after he picks one.
30. **Island approved by Swatantra and built** (16 Dec), in the shared `StepBar`, so Raise an NCR and
    the 8D flow both have it. The step on screen opens with its ring and result; the rest are icons.
31. **Ring and text come from the NCR's own records** (`features/ncr/stage-progress.ts`): parts blocked,
    causes decided, sections written, actions done. Steps with nothing to count (Approve, Check) keep an
    empty ring. Why: a made-up percentage would break trust.
32. **Icon names show on hover and keyboard focus, and "Next" (or "Now", when looking back) is written
    beside the capsule.** Why: icons alone have to be learned.
33. **The Quality Intelligence page is two cards: NCRs and 8D, and Traceability Q&A (asked by Swatantra, 20 Dec 2026).**
    It replaces the briefing (headline, four numbers, NCR list, Patterns, data status, tools row). Each card
    has one live line. Why: the page held about ten things before the choice people came to make; what needs
    you and the data status are already on the NCRs and 8D page. Given up: the spark line, median days to
    close, complaints in 30 days and parts to sort are on no screen now (`/ncrs/pulse` still returns them).
34. **The Quality agent button is not on this page.** Why: the Traceability card opens the same chat, and two
    ways to ask on one screen is one too many. It stays on the NCR pages.
35. **A card, its page and its breadcrumb use the same name.** Why: people should land where the card said.
36. **Light pages and cards are pure white, on every signed-in app screen (asked by Swatantra, 20 Dec 2026).**
    Set once in `frontend/src/styles/portal.css`; Signal is unchanged. Why: the warm off-white looked tinted.
    Given up: cards no longer stand out by tone in light mode, only by their border. Dark mode, the public site and Docs stay.
37. **One animated loader while content loads (asked by Swatantra, 20 Dec 2026):** a turning ball of dots with soft rings
    (`frontend/src/features/portal/loader.tsx`). It replaces the grey bars. Why: one sign for waiting, in the app's own dots; and the
    dashboard, Quality Intelligence, People and plant settings showed nothing at all. Violet only when the AI is at work.
    It waits 160 ms, so quick loads don't flash. Small spinners inside buttons stay: the button already says what happens.
    Given up: grey bars hint at the page's shape; the loader doesn't.
38. **Chat text is plain sans, at reading size (asked by Swatantra, 20 Dec 2026):** answers are 16 px in Traceability and 15 px in the
    Quality agent (were 25 and 21 px in Funnel Display). Why: a chat is read, not announced. Funnel Display stays for page titles,
    "What do you want to know?" and other headings.
