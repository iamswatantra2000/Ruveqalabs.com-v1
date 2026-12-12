# Fidelity check: does the code match the Figma design?

## 1. Reference images
`get_screenshot` for every screen and state frame, saved as
`.dev-squad/fidelity/figma/<screen-id>.png`. Note each frame's width and height and the
export scale (use 1× or 2×, and the same scale for the app screenshots).

## 2. App screenshots
Run the app (`npm run dev`, or a production build for final checks). With Playwright,
for each screen:
- viewport = Figma frame size, `deviceScaleFactor` = the export scale,
- same theme mode as the Figma frame,
- disable animations and the caret, wait for fonts (`document.fonts.ready`) and network idle,
- `fullPage: true` if the Figma frame is taller than the viewport,
- save to `.dev-squad/fidelity/app/<screen-id>.png`.

Sketch of the spec:
```ts
for (const s of screens) {
  await page.setViewportSize({ width: s.w, height: s.h });
  await page.goto(`${base}${s.route}?state=${s.state ?? "default"}`);
  await page.evaluate(() => document.fonts.ready);
  await page.addStyleTag({ content: "*{animation:none!important;transition:none!important;caret-color:transparent!important}" });
  await page.screenshot({ path: `.dev-squad/fidelity/app/${s.id}.png`, fullPage: true });
}
```

## 3. Diff
```
python3 scripts/visual_diff.py fidelity/figma/S01.png fidelity/app/S01.png fidelity/diff/S01.png
```
It prints the share of differing pixels, lists **hotspots** (small regions where many
pixels differ) and writes a diff image (differences in red). Exit code 0 = pass.
Pass: ≤ 2% on static screens. `PASS-REVIEW` means the total is fine but there are
hotspots: a 4px shift or a missing icon barely moves the total, so open the diff
image at every hotspot and either fix it or note why it is acceptable (for example,
browser vs Figma text anti-aliasing). Never mark a screen ✅ with an unexplained hotspot. Screens with generated imagery or charts: judge by the
diff image and allow more, with a note.

## 4. Read the diff, then fix
Most common causes, in order: wrong font or weight, missing letter-spacing or line
height, a gap/padding token off by one step, fill vs hug width, missing border or
shadow, image aspect ratio, icon size. Fix, re-shoot, re-diff.

## 5. Record
`fidelity.md`:
```
| Screen | State | Diff % | Status | Notes |
| S01-welcome | default | 0.8% | ✅ | — |
| S04-checkout | error | 3.1% | 🔁 | error text 14px, Figma 13px |
```
