import type { Metadata } from "next";
import { cookies } from "next/headers";

import { DeviceGate } from "@/components/shell/device-gate";
import { PageTransition } from "@/features/portal/page-transition";
import { StudioBar } from "@/features/studio/bar";
import { apiGet } from "@/lib/api/server";
import type { Me } from "@/lib/api/types";
import { parseTheme, THEME_COOKIE } from "@/lib/theme";

export const metadata: Metadata = {
  title: { default: "Rlabs Studio", template: "%s · Rlabs Studio" },
  icons: { icon: [{ url: "/brand/studio-favicon.svg", type: "image/svg+xml" }] },
};

/** Rlabs Studio's shell. `studio` turns Signal's names into Studio's colours
 *  (design-system/rlabs-studio); everything else is the portal's own look. */
export default async function Layout({ children }: { children: React.ReactNode }) {
  const theme = parseTheme((await cookies()).get(THEME_COOKIE)?.value);
  const me = await apiGet<Me>("/auth/me");
  return (
    <PageTransition>
      <DeviceGate>
        <div className="pt studio">
          <div aria-hidden className="pt-stage" />
          <a href="#main" className="sr-only focus:not-sr-only focus:fixed focus:top-2 focus:left-2 focus:z-50 focus:rounded-button focus:bg-raised focus:px-3 focus:py-2">
            Skip to content
          </a>
          <StudioBar me={me} theme={theme} />
          <main id="main">{children}</main>
        </div>
      </DeviceGate>
    </PageTransition>
  );
}
