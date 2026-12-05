import path from "node:path";
import type { NextConfig } from "next";

const API_ORIGIN = process.env.API_ORIGIN ?? "http://127.0.0.1:8010";

const config: NextConfig = {
  // Repo root, so CSS and fonts can come straight from design-system/signal (single source).
  turbopack: { root: path.resolve(import.meta.dirname, "..") },
  poweredByHeader: false,
  // Dev-only badge; bottom-left would cover the rail's "Audit trail on" card.
  devIndicators: { position: "bottom-right" },
  reactStrictMode: true,
  // One origin for the browser: /api/* goes to the FastAPI app, so cookies stay first-party.
  async rewrites() {
    return [{ source: "/api/:path*", destination: `${API_ORIGIN}/:path*` }];
  },
};

export default config;
