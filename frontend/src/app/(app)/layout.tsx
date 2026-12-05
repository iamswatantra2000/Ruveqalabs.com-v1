import { cookies } from "next/headers";

import { LeftRail } from "@/components/shell/left-rail";
import { TopBar } from "@/components/shell/top-bar";
import { parseTheme, THEME_COOKIE } from "@/lib/theme";

/** Workspace shell: top bar over rail + canvas. Sign-in gating arrives with T0.10. */
export default async function Layout({ children }: { children: React.ReactNode }) {
  const theme = parseTheme((await cookies()).get(THEME_COOKIE)?.value);
  return (
    <>
      <a
        href="#main"
        className="sr-only focus:not-sr-only focus:fixed focus:top-2 focus:left-2 focus:z-50 focus:rounded-button focus:bg-raised focus:px-3 focus:py-2"
      >
        Skip to content
      </a>
      <TopBar theme={theme} />
      <div className="flex">
        <LeftRail />
        <main id="main" className="min-w-0 flex-1 px-6 pt-5 pb-12">
          {children}
        </main>
      </div>
    </>
  );
}
