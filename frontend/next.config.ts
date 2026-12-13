import path from "node:path";
import type { NextConfig } from "next";

// API_URL wins over the older API_ORIGIN (src/lib/api/origin.ts).
const API_ORIGIN = process.env.API_URL ?? process.env.API_ORIGIN ?? "http://127.0.0.1:8010";

const config: NextConfig = {
  // Repo root, so CSS and fonts can come straight from design-system/signal (single source).
  turbopack: { root: path.resolve(import.meta.dirname, "..") },
  poweredByHeader: false,
  // Dev-only badge; bottom-left would cover the rail's "Audit trail on" card.
  devIndicators: { position: "bottom-right" },
  reactStrictMode: true,
  // One origin for the browser: /api/* goes to the FastAPI app, so cookies stay first-party.
  // Docs v2 (content/docs/STRUCTURE.md): old section URLs move to the three new sections.
  async redirects() {
    const moved: Record<string, string> = {
      "get-started/what-is-ruveqalabs": "product/what-is-ruveqalabs",
      "get-started/quick-start": "product/quick-start",
      "reference/glossary": "product/glossary",
      "planned/spc-drift-early-warning": "product/spc-drift-early-warning",
      "learn/8d-method": "quality/8d-method",
      "learn/describe-a-problem": "quality/describe-a-problem",
      "learn/5-why-and-fishbone": "quality/5-why-and-fishbone",
      "learn/linked-is-not-caused": "quality/linked-is-not-caused",
      "learn/what-is-an-mes": "mes/what-is-an-mes",
      "learn/genealogy-and-traceability": "mes/genealogy-and-traceability",
    };
    return [
      ...Object.entries(moved).map(([from, to]) => ({ source: `/docs/${from}`, destination: `/docs/${to}`, permanent: true })),
      { source: "/docs/learn", destination: "/docs/quality", permanent: true },
      { source: "/docs/academy", destination: "/docs", permanent: true },
    ];
  },
  async rewrites() {
    return [{ source: "/api/:path*", destination: `${API_ORIGIN}/:path*` }];
  },
};

export default config;
