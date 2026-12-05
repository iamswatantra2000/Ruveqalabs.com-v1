import type { Metadata } from "next";
import { cookies } from "next/headers";

import { parseTheme, THEME_COOKIE } from "@/lib/theme";
import "@/styles/globals.css";

export const metadata: Metadata = {
  title: { default: "Ruveqalabs", template: "%s · Ruveqalabs" },
  description: "Manufacturing quality: NCRs, 8Ds and CAPA from your MES data.",
  // Signal's favicon.svg (the flat cut for tab size) relies on outside CSS for its colours, so a
  // browser tab shows it blank. public/brand/favicon.svg is the same cut with the mark's Cobalt
  // colours inside it (light and dark tab bars); the PNGs cover Safari and home screens.
  icons: {
    icon: [
      { url: "/brand/favicon.svg", type: "image/svg+xml" },
      { url: "/brand/favicon-32.png", sizes: "32x32", type: "image/png" },
    ],
    apple: { url: "/brand/apple-icon.png", sizes: "180x180" },
  },
};

export default async function RootLayout({ children }: { children: React.ReactNode }) {
  // Theme comes from a cookie so the server renders the right one: no flash on load.
  const theme = parseTheme((await cookies()).get(THEME_COOKIE)?.value);
  return (
    // suppressHydrationWarning: the site's intro gate sets html[data-intro] before React loads.
    <html lang="en" data-theme={theme} suppressHydrationWarning>
      <body className="min-h-dvh bg-canvas text-fg-primary type-body antialiased">{children}</body>
    </html>
  );
}
