# Squad room: design squad × dev squad, landing v2 build (2026-12-06)

The design squad (Maya, Arjun, Leo, Zara) and the dev squad (Kabir, Nisha, Rohan, Ira) both reviewed the Figma file (desktop 33:2, mobile 42:247, menu 45:416, motion spec 37:390). The Director then settled every point where they disagreed.

## Director rulings
| Topic | Ruling | Why |
|---|---|---|
| Privacy | Route `/preview/landing`. It renders only in `next dev` and calls `notFound()` in production builds. The production proxy also redirects it to "/". | Swatantra asked for a page only he can see. Two locks mean it can't leak through a deploy. |
| Colour | Semantic tokens only, via `color-mix(var(--token), transparent)`. No primitive ramps. | tokens.css says primitives are not for components, and `make web-check` must pass. |
| Iris | Iris on its own is used only on AI elements (AI chip, D4 draft, AI note, Ask answer). Swatantra kept the violet brand look, so Signal now has `brand-*` tokens for marketing only (README rules 6 and 8). The cobalt→iris gradient is used on the headline accent line, the New pill, trust checks, feature tiles and the Ask send button. | Swatantra, 2026-12-06: "keep violet and update it into the design system". |
| Tabs | All 4 tabs get real content (design squad copy). They use the ARIA tablist pattern, deep links (#spc-drift…), and scroll sideways on mobile. | The Figma shows only one tab's content. |
| Ask box | The 3 chips play typed question → streamed answer → citation chips. Free text gets a canned "preview" reply. Answers are labelled "Example data". | Real behaviour, with no fake claims. |
| One primary | The nav "Book a demo" is a ghost button until the hero CTA scrolls out of view, then becomes primary. | Signal: one primary per view. |
| Nav | "Customers" becomes "How it works", because we have no customers yet. Product and Solutions are anchors for now, with no dropdowns. | No fake proof. Keep the preview small. |
| 529 dot | It reads "529 · Above USL" with the danger dot. | Status is never colour-only. |
| Hero line | The art is a raster, so the "line draw" is a 900 ms clip-path wipe left → right, then a sphere glow pulse. | The 900 ms display exception was approved earlier. |
| 8D card | Edit/Accept work. Accept changes the status chip to "Engineer approved". | Demo of "human decides". |
| CTAs | "Book a demo" / "Talk to us" show an inline note: "Preview: booking opens at launch". The newsletter has invalid/sending/done states with no network call. | It's private, so nothing is sent anywhere. |
| Logo intro | Plays on every page load (reuses `features/waitlist/logo-intro.tsx`). The hero timeline starts when it hands over. Skipped under reduced motion; Esc, Enter, click or "Skip intro" cuts it. | Swatantra asked for it on 2026-12-06. This replaces the earlier "not on the preview" ruling. |
| Verification | Headless Chrome screenshots at 1440 and 390 compared side by side with the Figma PNGs. No new dependency. | Playwright is not installed. Chrome is. |
| Proxy `.jpg` gap | Recorded for launch: the matcher must skip `/landing/` before the page goes public. Not changed now. | The route is private, so it has no effect today. |

## Icons (Signal set / lucide)
lock (Read-only to your MES) · building-2 (Runs where you need it) · file-up (Starts with your Excel)

## Added after Swatantra's request (teaser video)
- "See it work · 0:40" opens the 40 s teaser (public/landing/teaser.mp4) in a modal <dialog>. The video loads only on open, autoplays with controls, and pauses on close. The poster is the "It finds the signal" frame (12 s).
