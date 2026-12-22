import type { Metadata } from "next";
import Link from "next/link";

import { btn, Crumbs } from "@/features/ncr/flow-ui";
import { PLACES } from "@/features/portal/no-access";

export const metadata: Metadata = { title: "Not open for your role" };

/** Someone opened a page their role doesn't include: say so, and offer the way back. */
export default async function Page({ searchParams }: { searchParams: Promise<{ to?: string }> }) {
  const { to = "" } = await searchParams;
  const place = Object.hasOwn(PLACES, to) ? PLACES[to] : "this page";
  return (
    <div className="flex flex-col items-start gap-8">
      <header className="flex flex-col gap-3">
        <Crumbs root={[{ label: "Products", href: "/dashboard" }, { label: "Not open for you" }]} />
        <h1 className="fl-h1 text-fg-primary">Your role doesn&apos;t include {place}</h1>
        <p className="max-w-xl type-body text-fg-secondary">Nothing is broken. If it&apos;s part of your work, ask your plant admin to add it to your role.</p>
      </header>
      <Link href="/dashboard" transitionTypes={["nav-back"]} className={btn.primary}>
        Back to your products
      </Link>
    </div>
  );
}
