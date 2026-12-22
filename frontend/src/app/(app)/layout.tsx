import { cookies } from "next/headers";
import { redirect } from "next/navigation";

import { DeviceGate } from "@/components/shell/device-gate";
import { PortalBar } from "@/components/shell/portal-bar";
import { QualityAgent } from "@/features/ask/agent";
import { askPlants } from "@/features/ask/plants";
import { openTools, QUALITY } from "@/features/portal/catalog";
import { noAccess } from "@/features/portal/no-access";
import { PageTransition } from "@/features/portal/page-transition";
import { apiGet } from "@/lib/api/server";
import type { Me } from "@/lib/api/types";
import { parseTheme, THEME_COOKIE } from "@/lib/theme";

/** The 8D app wears the same shell as the Quality Intelligence hub: dotted stage, portal bar,
 *  and a breadcrumb in each page instead of a left rail. Signed-in only: /auth/me answers 401
 *  for a missing or ended session and apiGet sends the visitor to /sign-in. */
export default async function Layout({ children }: { children: React.ReactNode }) {
  const theme = parseTheme((await cookies()).get(THEME_COOKIE)?.value);
  const me = await apiGet<Me>("/auth/me");
  // These pages are all Quality Intelligence. IT works in MES Intelligence only (D-029).
  if (!openTools(QUALITY, me).length) redirect(noAccess("/quality"));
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
        <main id="main" className="mx-auto max-w-[1120px] px-8 pt-14 pb-24">
          {children}
        </main>
        <QualityAgent plants={askPlants(me)} person={me.user.id} />
      </div>
    </DeviceGate>
    </PageTransition>
  );
}
