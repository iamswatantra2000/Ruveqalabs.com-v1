"use client";

import { useRouter } from "next/navigation";
import { startTransition } from "react";

import { btn, Crumbs } from "@/features/ncr/flow-ui";

export default function ErrorPage({ reset }: { error: Error; reset: () => void }) {
  const router = useRouter();
  return (
    <div className="flex flex-col items-start gap-8">
      <header role="alert" className="flex flex-col gap-3">
        <Crumbs root={[{ label: "Quality Intelligence", href: "/quality" }, { label: "Supplier quality" }]} />
        <h1 className="fl-h1 text-fg-primary">Couldn&apos;t load the suppliers</h1>
        <p className="type-body text-fg-secondary">Nothing was changed. Check the connection and try again.</p>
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
