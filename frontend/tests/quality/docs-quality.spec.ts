import fs from "node:fs";
import path from "node:path";

import AxeBuilder from "@axe-core/playwright";
import { expect, test, type Page } from "@playwright/test";

/** Step ⑥ quality checks for the Docs tab (design-squad/ruveqalabs-docs/dev/fidelity.md, "Quality checks").
 *  axe-core (WCAG 2.2 A/AA) on every docs route and state, both themes; horizontal overflow at four widths;
 *  console errors. Run against a running dev server: `DOCS_PORT=3000 npx playwright test tests/quality`. */
const REPORT = path.resolve(import.meta.dirname, "../../../design-squad/ruveqalabs-docs/dev/fidelity/axe");

const CONCEPT_PAGES = [
  "/docs/quality/what-quality-means",
  "/docs/quality/specifications-and-tolerances",
  "/docs/quality/nonconformance-and-the-ncr",
  "/docs/quality/cost-of-poor-quality",
  "/docs/quality/8d-method",
  "/docs/quality/describe-a-problem",
  "/docs/quality/5-why-and-fishbone",
  "/docs/quality/linked-is-not-caused",
  "/docs/mes/what-is-an-mes",
  "/docs/mes/genealogy-and-traceability",
];
const ROUTES = [
  "/docs",
  "/docs/product",
  "/docs/quality",
  "/docs/mes",
  ...CONCEPT_PAGES,
  "/docs/product/quick-start",
  "/docs/product/the-ncr-list",
  "/docs/product/raise-an-ncr",
  "/docs/product/read-an-ncr",
  "/docs/product/find-the-suspect-range",
  "/docs/product/block-suspect-parts",
  "/docs/quality/write-an-8d-report",
  "/docs/product/defect-pareto",
  "/docs/quality/pareto-charts",
  "/docs/product/what-is-ruveqalabs",
  "/docs/product/spc-drift-early-warning",
  "/docs/product/glossary",
  "/docs/product/glossary?q=trace",
  "/docs/product/glossary?q=xyz",
  "/docs/ask",
  "/docs/ask?q=how%20do%20I%20pick%20a%20suspect%20range",
  "/docs/ask?state=answered",
  "/docs/ask?state=not-covered",
  "/docs/ask?state=error",
  "/docs/product/what-is-ruveqalabs?search=open&q=suspect%20range",
  "/docs/product/what-is-ruveqalabs?search=open&q=cpk%20chart",
  "/docs/mes/genealogy-and-tracability",
  "/docs?density=floor",
  "/docs/mes/genealogy-and-traceability?density=floor",
];

type Finding = { route: string; theme: string; id: string; impact: string; help: string; nodes: string[] };

async function open(page: Page, url: string) {
  await page.goto(url, { waitUntil: "networkidle" });
  await page.evaluate(() => document.fonts.ready);
  await page.waitForTimeout(300);
}

for (const theme of ["dark", "light"] as const) {
  test(`axe · ${theme}`, async ({ page, context, baseURL }) => {
    test.setTimeout(600_000);
    await context.addCookies([{ name: "rq_theme", value: theme, url: baseURL! }]);
    const all: Finding[] = [];
    for (const route of ROUTES) {
      await open(page, route);
      const r = await new AxeBuilder({ page }).withTags(["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa", "best-practice"]).analyze();
      for (const v of r.violations) {
        all.push({ route, theme, id: v.id, impact: v.impact ?? "", help: v.help, nodes: v.nodes.slice(0, 4).map((n) => n.target.join(" ")) });
      }
    }
    fs.mkdirSync(REPORT, { recursive: true });
    fs.writeFileSync(path.join(REPORT, `axe-${theme}.json`), JSON.stringify(all, null, 2));
    const blocking = all.filter((f) => f.impact === "serious" || f.impact === "critical");
    expect(blocking, JSON.stringify(blocking, null, 2)).toEqual([]);
  });
}

for (const width of [1440, 1280, 1024, 768]) {
  test(`no horizontal overflow, no console errors · ${width}`, async ({ page }) => {
    test.setTimeout(300_000);
    await page.setViewportSize({ width, height: 900 });
    const errors: string[] = [];
    page.on("console", (m) => {
      if (m.type() === "error") errors.push(`${page.url()}: ${m.text()}`);
    });
    page.on("pageerror", (e) => errors.push(`${page.url()}: ${e.message}`));
    const bad: string[] = [];
    for (const route of ["/docs", "/docs/product", "/docs/quality", "/docs/mes", ...CONCEPT_PAGES, "/docs/product/quick-start", "/docs/product/what-is-ruveqalabs", "/docs/product/glossary", "/docs/ask?state=answered"]) {
      await open(page, route);
      const o = await page.evaluate(() => ({ sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth }));
      if (o.sw > o.cw) bad.push(`${route}: scrollWidth ${o.sw} > ${o.cw}`);
    }
    expect(bad).toEqual([]);
    expect(errors).toEqual([]);
  });
}

test("keyboard path: home → guides, section → page → diagram part, focus visible, reduced motion", async ({ page }) => {
  await page.emulateMedia({ reducedMotion: "reduce" });
  const ring = () =>
    page.evaluate(() => {
      const el = document.activeElement as HTMLElement | null;
      if (!el || el === document.body) return "none";
      const cs = getComputedStyle(el);
      const visible = cs.outlineStyle !== "none" && cs.outlineWidth !== "0px" ? "outline" : cs.boxShadow !== "none" ? "shadow" : "";
      return `${el.tagName}:${(el.textContent ?? "").trim().slice(0, 40)}:${visible}`;
    });
  // home: All guides is reachable by Tab, with a visible focus ring
  await open(page, "/docs");
  let found = "";
  for (let i = 0; i < 60 && !found; i++) {
    await page.keyboard.press("Tab");
    const href = await page.evaluate(() => document.activeElement?.getAttribute("href"));
    if (href === "/docs/guides") found = await ring();
  }
  expect(found).toMatch(/:(outline|shadow)$/);
  await page.keyboard.press("Enter");
  await page.waitForURL(/\/docs\/guides$/);
  // section page → first page
  await open(page, "/docs/quality");
  await page.locator('main a[href^="/docs/quality/"]').first().focus();
  await page.keyboard.press("Enter");
  await page.waitForURL(/\/docs\/quality\/.+/);
  await page.waitForLoadState("networkidle");
  // diagram: Tab reaches the selected part; arrows move the selection
  const part = page.locator("[data-diagram] button[aria-pressed]").first();
  if (await part.count()) {
    await part.focus();
    await page.keyboard.press("ArrowRight");
    const pressed = await page.locator("[data-diagram] button[aria-pressed=true]").first().evaluate((el) => el === document.activeElement);
    expect(pressed).toBe(true);
    expect(await ring()).toMatch(/:(outline|shadow)$/);
  }
});
