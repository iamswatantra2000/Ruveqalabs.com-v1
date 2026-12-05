import type { Metadata } from "next";
import { cookies } from "next/headers";

import favicon from "../../../design-system/signal/assets/Logos/favicon.svg";
import { parseTheme, THEME_COOKIE } from "@/lib/theme";
import "@/styles/globals.css";

export const metadata: Metadata = {
  title: { default: "Ruveqalabs", template: "%s · Ruveqalabs" },
  description: "Manufacturing quality: NCRs, 8Ds and CAPA from your MES data.",
  icons: { icon: favicon.src },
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
