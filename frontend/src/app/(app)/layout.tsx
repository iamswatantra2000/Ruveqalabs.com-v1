import { cookies } from "next/headers";

import { LeftRail } from "@/components/shell/left-rail";
import { TopBar } from "@/components/shell/top-bar";
import { apiGet } from "@/lib/api/server";
import type { Me } from "@/lib/api/types";
import { parseTheme, THEME_COOKIE } from "@/lib/theme";

/** Workspace shell: top bar over rail + canvas. Signed-in only: /auth/me answers 401 for a
 *  missing or ended session and apiGet sends the visitor to /sign-in. */
export default async function Layout({ children }: { children: React.ReactNode }) {
  const theme = parseTheme((await cookies()).get(THEME_COOKIE)?.value);
  const me = await apiGet<Me>("/auth/me");
  return (
    <>
      <a
        href="#main"
        className="sr-only focus:not-sr-only focus:fixed focus:top-2 focus:left-2 focus:z-50 focus:rounded-button focus:bg-raised focus:px-3 focus:py-2"
      >
        Skip to content
      </a>
      <TopBar theme={theme} me={me} />
      <div className="flex">
        <LeftRail />
        <main id="main" className="min-w-0 flex-1 px-6 pt-5 pb-12">
          {children}
        </main>
      </div>
    </>
  );
}
