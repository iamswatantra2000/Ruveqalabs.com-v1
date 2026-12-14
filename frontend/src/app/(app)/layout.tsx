import { cookies } from "next/headers";

import { DeviceGate } from "@/components/shell/device-gate";
import { PageTransition } from "@/features/portal/page-transition";
import { LeftRail, type RailData } from "@/components/shell/left-rail";
import { TopBar } from "@/components/shell/top-bar";
import { apiGet } from "@/lib/api/server";
import type { DataHealth, Me, NcrList } from "@/lib/api/types";
import { parseTheme, THEME_COOKIE } from "@/lib/theme";

/** Workspace shell v2 (Figma 21:1167): gradient wash, glass top bar over rail + canvas.
 *  Signed-in only: /auth/me answers 401 for a missing or ended session and apiGet sends the
 *  visitor to /sign-in. The rail's counts are best effort: a role without access sees none. */
export default async function Layout({ children }: { children: React.ReactNode }) {
  const theme = parseTheme((await cookies()).get(THEME_COOKIE)?.value);
  const [me, ncrs, health] = await Promise.all([
    apiGet<Me>("/auth/me"),
    apiGet<NcrList>("/ncrs").catch(() => null),
    apiGet<DataHealth>("/imports/health").catch(() => null),
  ]);
  const rail: RailData = {
    openNcrs: ncrs ? ncrs.items.filter((n) => n.status !== "closed").length : null,
    mes: (health?.plants ?? []).map((p) => ({ plant: p.plant_name, lastAt: p.last_at })),
  };
  return (
    // isolate: the fixed wash (z -1) paints above the body's canvas fill, below everything else.
    <PageTransition>
    <DeviceGate>
    <div className="relative isolate min-h-dvh">
      <div aria-hidden className="app-wash" />
      <a
        href="#main"
        className="sr-only focus:not-sr-only focus:fixed focus:top-2 focus:left-2 focus:z-50 focus:rounded-button focus:bg-raised focus:px-3 focus:py-2"
      >
        Skip to content
      </a>
      <TopBar theme={theme} me={me} />
      <div className="flex">
        <LeftRail data={rail} />
        <main id="main" className="min-w-0 flex-1 px-10 pt-9 pb-16">
          {children}
        </main>
      </div>
    </div>
    </DeviceGate>
    </PageTransition>
  );
}
