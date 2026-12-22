import type { Metadata } from "next";

import { Logo } from "@/components/shell/logo";
import { Lost } from "@/features/portal/lost";

export const metadata: Metadata = { title: "Page not found" };

/** Any address with no page. No sign-in is assumed: "your products" asks for it if needed. */
export default function NotFound() {
  return (
    <div className="pt">
      <div aria-hidden className="pt-stage" />
      <header className="mx-auto flex h-[72px] max-w-[1120px] items-center px-8">
        <Logo href="/" />
      </header>
      <main id="main">
        <Lost back={{ href: "/dashboard", label: "Go to your products" }} />
      </main>
    </div>
  );
}
