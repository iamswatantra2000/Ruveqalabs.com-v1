import { cookies } from "next/headers";

import { DeviceGate } from "@/components/shell/device-gate";
import { QualityAgent } from "@/features/ask/agent";
import { askPlants } from "@/features/ask/plants";
import { PageTransition } from "@/features/portal/page-transition";
import { PortalBar } from "@/components/shell/portal-bar";
import { apiGet } from "@/lib/api/server";
import type { Me } from "@/lib/api/types";
import { parseTheme, THEME_COOKIE } from "@/lib/theme";

/** Portal shell: the product dashboard and each section's hub. Signed-in only (/auth/me sends a
 *  visitor without a session to /sign-in). The landing look in both themes (styles/portal.css). */
export default async function Layout({ children }: { children: React.ReactNode }) {
  const theme = parseTheme((await cookies()).get(THEME_COOKIE)?.value);
  const me = await apiGet<Me>("/auth/me");
  return (
    <PageTransition>
    <DeviceGate>
      <div className="pt">
        <div aria-hidden className="pt-stage" />
        <a
          href="#main"
          className="sr-only focus:not-sr-only focus:fixed focus:top-2 focus:left-2 focus:z-50 focus:rounded-button focus:bg-raised focus:px-3 focus:py-2"
        >
          Skip to content
        </a>
        <PortalBar me={me} theme={theme} />
        <main id="main" className="mx-auto max-w-[1120px] px-8 pt-16 pb-24">
          {children}
        </main>
        <QualityAgent plants={askPlants(me)} person={me.user.id} />
      </div>
    </DeviceGate>
    </PageTransition>
  );
}
