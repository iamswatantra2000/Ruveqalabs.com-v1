import { defineConfig } from "@playwright/test";

/** Fidelity screenshots for the Docs tab (design-squad/ruveqalabs-docs/dev/build-plan.md).
 *  Uses the installed Google Chrome (channel "chrome"), so no browser download is needed.
 *  Starts `next dev` on DOCS_PORT (default 3117) unless one is already running there. */
const PORT = Number(process.env.DOCS_PORT ?? 3117);

export default defineConfig({
  testDir: "./tests",
  timeout: 60_000,
  fullyParallel: false,
  workers: 2,
  reporter: [["list"]],
  use: {
    baseURL: `http://localhost:${PORT}`,
    channel: "chrome",
    headless: true,
    viewport: { width: 1440, height: 900 },
    colorScheme: "dark",
  },
  webServer: {
    command: `npx next dev --port ${PORT}`,
    url: `http://localhost:${PORT}/docs`,
    reuseExistingServer: true,
    timeout: 120_000,
  },
});
