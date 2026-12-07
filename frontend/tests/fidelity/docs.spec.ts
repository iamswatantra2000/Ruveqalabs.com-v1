import path from "node:path";

import { expect, test } from "@playwright/test";

/** One full-page screenshot per Figma reference (design-squad/ruveqalabs-docs/dev/fidelity/figma),
 *  written next to it in ../code for Ira's side-by-side check. Run: `npx playwright test`. */
const OUT = path.resolve(import.meta.dirname, "../../../design-squad/ruveqalabs-docs/dev/fidelity/code");

type Shot = { id: string; url: string; width?: number; height?: number; full?: boolean };

const SHOTS: Shot[] = [
  { id: "D01-docs-home-returning", url: "/docs" },
  { id: "D01-docs-home-first-visit", url: "/docs?state=first-visit" },
  { id: "D02-learn-track", url: "/docs/learn" },
  { id: "D02-learn-track-storage-blocked", url: "/docs/learn?state=storage-blocked" },
  { id: "D02-learn-track-all-done", url: "/docs/learn?state=all-done" },
  { id: "D03-lesson-8d", url: "/docs/learn/8d-method" },
  { id: "D04-lesson-genealogy", url: "/docs/learn/genealogy-and-traceability" },
  { id: "D06-tutorial-quickstart", url: "/docs/get-started/quick-start" },
  { id: "D07-explain-what-is", url: "/docs/get-started/what-is-ruveqalabs" },
  { id: "D08-glossary", url: "/docs/reference/glossary" },
  { id: "D08-glossary-filtered", url: "/docs/reference/glossary?q=trace" },
  { id: "D08-glossary-no-match", url: "/docs/reference/glossary?q=xyz" },
  { id: "D08-glossary-link-copied", url: "/docs/reference/glossary?state=link-copied" },
  { id: "D09-search-results", url: "/docs/get-started/what-is-ruveqalabs?search=open&q=suspect%20range", full: false },
  { id: "D09-search-empty", url: "/docs/get-started/what-is-ruveqalabs?search=open", full: false },
  { id: "D09-search-no-results", url: "/docs/get-started/what-is-ruveqalabs?search=open&q=cpk%20chart", full: false },
  { id: "D09-search-loading", url: "/docs/get-started/what-is-ruveqalabs?search=open&q=suspect&state=loading", full: false },
  { id: "D09-search-unavailable", url: "/docs/get-started/what-is-ruveqalabs?search=open&q=cpk%20chart&state=unavailable", full: false },
  { id: "D10-planned-module", url: "/docs/planned/spc-drift-early-warning" },
  { id: "D11-academy-progress", url: "/docs/academy" },
  { id: "D11-academy-empty-visitor", url: "/docs/academy?state=empty" },
  { id: "D12-ask-docs-answer", url: "/docs/ask?state=answered" },
  { id: "D12-ask-docs-honest", url: "/docs/ask?q=how%20do%20I%20pick%20a%20suspect%20range" },
  { id: "D13-lesson-floor-1024", url: "/docs/learn/genealogy-and-traceability?density=floor", width: 1024, height: 768 },
  { id: "D13-floor-nav-open", url: "/docs/learn/genealogy-and-traceability?density=floor&nav=open", width: 1024, height: 768, full: false },
  { id: "D13-floor-toc-open", url: "/docs/learn/genealogy-and-traceability?density=floor&toc=open", width: 1024, height: 768, full: false },
  { id: "D14-not-found", url: "/docs/learn/genealogy-and-tracability", full: false },
  { id: "D14-offline", url: "/docs/dev-states/d14?state=offline", full: false },
  { id: "D14-render-error", url: "/docs/dev-states/d14?state=render-error", full: false },
  { id: "D14-loading", url: "/docs/learn/8d-method?state=loading", full: false },
];

for (const s of SHOTS) {
  test(s.id, async ({ page }) => {
    if (s.width) await page.setViewportSize({ width: s.width, height: s.height ?? 900 });
    await page.goto(s.url, { waitUntil: "networkidle" });
    await expect(page.locator("#docs-root")).toBeVisible();
    await page.waitForTimeout(400); // fonts, progress hydration, overlay transitions
    await page.screenshot({ path: path.join(OUT, `${s.id}.png`), fullPage: s.full ?? true, animations: "disabled" });
  });
}
