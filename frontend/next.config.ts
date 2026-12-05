import path from "node:path";
import type { NextConfig } from "next";

const config: NextConfig = {
  // Repo root, so CSS and fonts can come straight from design-system/signal (single source).
  turbopack: { root: path.resolve(import.meta.dirname, "..") },
  poweredByHeader: false,
  // Dev-only badge; bottom-left would cover the rail's "Audit trail on" card.
  devIndicators: { position: "bottom-right" },
  reactStrictMode: true,
};

export default config;
