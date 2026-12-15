# Full flow redesign · brief (14 Dec)

Swatantra: "design all the steps again, the complete flow", matching the Briefing screen that is
built at /quality (Direction A). Design in Figma first (file LxUhVPPO3S4NB4lGIu3ASV, same
Semantic Light/Dark variables and QI components); build only after he approves.

## Look (match /quality)
Dotted wash top-left only; solid qi-cards; one-sentence headline; one primary button on the
right; 40 px between sections; rows show title + number + age, no chips that repeat the rail;
Funnel Display numbers; iris only for AI; light and dark.

## Screens, in flow order
1. Sign-in (auth)                          app/(auth)/sign-in
2. Products dashboard                      app/(portal)/dashboard
3. Quality Intelligence · Briefing (done)  app/(portal)/quality
4. 8D home                                 app/(app)/home
5. NCR list (+ peek, caught up)            app/(app)/ncrs
6. Raise an NCR (guided, MES import)       app/(app)/ncrs/new
7. NCR workspace · Contain                 app/(app)/ncrs/[id] (containment)
8. Find cause                              app/(app)/ncrs/[id] (investigation)
9. Write 8D (AI draft)                     app/(app)/ncrs/[id] (eightd)
10. Approve                                app/(app)/ncrs/[id] (in_review)
11. Act and close                          app/(app)/ncrs/[id] (capa)
12. 8D report (print)                      app/(app)/ncrs/[id]/report

Each in light and dark, with empty, loading and error states where they apply.

## Done
All 12 in Figma, both themes, states audited (0 unbound colours, no text overflow), shown to
Swatantra; build only on his "I love it".
