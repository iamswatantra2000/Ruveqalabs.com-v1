"use client";

import { useRouter } from "next/navigation";
import { startTransition } from "react";

import { btn } from "@/features/ncr/flow-ui";

export default function ErrorPage({ reset }: { error: Error; reset: () => void }) {
  const router = useRouter();
  return (
    <div role="alert" className="mx-auto flex max-w-[560px] flex-col items-center gap-5 px-8 pt-40 text-center">
      <h1 className="st-title text-fg-primary">This page didn&apos;t open</h1>
      <p className="st-body text-fg-secondary">Nothing was changed. Check the connection and try again.</p>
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
