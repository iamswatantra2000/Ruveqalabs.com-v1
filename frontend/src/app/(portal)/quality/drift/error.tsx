"use client";

import { useRouter } from "next/navigation";
import { startTransition } from "react";

import { btn, Crumbs } from "@/features/ncr/flow-ui";

export default function ErrorPage({ reset }: { error: Error; reset: () => void }) {
  const router = useRouter();
  return (
    <div className="flex flex-col items-start gap-8">
      <header role="alert" className="flex flex-col gap-3">
        <Crumbs root={[{ label: "Quality Intelligence", href: "/quality" }, { label: "Drift warnings" }]} />
        <h1 className="fl-h1 text-fg-primary">The warnings didn&apos;t load</h1>
        <p className="type-body text-fg-secondary">Your data is safe. Try again in a moment.</p>
      </header>
      <button
        type="button"
        className={btn.primary}
        onClick={() =>
          startTransition(() => {
            router.refresh();
            reset();
          })
        }
      >
        Try again
      </button>
    </div>
  );
}
