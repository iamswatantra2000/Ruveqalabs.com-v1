"use client";

import { useRouter } from "next/navigation";
import { startTransition } from "react";

import { btn, Calm, FlowHeader } from "@/features/ncr/flow-ui";

/** The page's data could not be loaded (Figma S4). */
export default function ErrorPage({ reset }: { error: Error; reset: () => void }) {
  const router = useRouter();
  return (
    <div className="flex flex-col gap-10">
      <FlowHeader eyebrow="Quality Intelligence" lead="We couldn't load this page." rest="Your data is safe.">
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
      </FlowHeader>
      <Calm title="The plant server didn't answer">Check your connection and try again. If it keeps happening, tell your plant admin.</Calm>
    </div>
  );
}
