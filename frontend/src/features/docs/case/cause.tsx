"use client";

import { useRef, useState } from "react";

import { buttonClass } from "@/features/docs/components/button-styles";

import { Result } from "./parts";

const CHAINS = [
  {
    tab: "Why it happened",
    whys: [
      ["Why did the brackets crack?", "They were bent too tightly, with too much force."],
      ["Why too tightly?", "The bend on the new die was 1.6 mm. The drawing asks for 2.0 mm."],
      ["Why was the die wrong?", "It came back that way from a regrind, when a worn tool is reshaped."],
      ["Why did nobody notice?", "The first check measured sizes only, not the bend."],
      ["Why only sizes?", "The checklist after a regrind doesn’t list the bend."],
    ],
    title: "That’s the root cause: a missing line on a checklist.",
    body: "Nobody is to blame. The process let a wrong die through, and you can fix a process.",
  },
  {
    tab: "Why it wasn’t caught",
    whys: [
      ["Why did cracked parts get through?", "The crack check missed them on the night shift."],
      ["Why did it miss them?", "One person ran the press and the crack check. Their inspection certificate had expired."],
      ["Why was that allowed?", "Nothing checks certificates when people are put on a station."],
    ],
    title: "That’s the second root cause: nobody checks who is certified.",
    body: "Every case needs both answers. Otherwise the next problem gets through the same way.",
  },
] as const;

/** Step 3: ask why, one answer at a time, for both questions an 8D must answer. */
export function Cause() {
  const [tab, setTab] = useState(0);
  const [shown, setShown] = useState([2, 1]);
  const last = useRef<HTMLLIElement>(null);
  const chain = CHAINS[tab]!;
  const n = shown[tab]!;
  const done = n === chain.whys.length;

  function ask() {
    setShown((s) => s.map((v, i) => (i === tab ? v + 1 : v)));
    // The button goes away with the last answer, so the focus moves to that answer.
    if (n + 1 === chain.whys.length) requestAnimationFrame(() => last.current?.focus());
  }

  return (
    <>
      <div role="group" aria-label="Two questions" className="flex gap-1 self-start rounded-xl border border-default p-1">
        {CHAINS.map((c, i) => (
          <button
            key={c.tab}
            type="button"
            aria-pressed={i === tab}
            onClick={() => setTab(i)}
            className={`min-h-11 rounded-[9px] px-3 transition-colors duration-fast sm:px-5 ${i === tab ? "bg-accent-subtle type-docs-small-strong text-accent-fg" : "type-docs-small text-fg-secondary hover:text-fg-primary"}`}
          >
            {c.tab}
          </button>
        ))}
      </div>
      <ol aria-live="polite" className="flex flex-col">
        {chain.whys.slice(0, n).map(([q, a], i) => (
          <li
            key={q}
            ref={i === n - 1 ? last : undefined}
            tabIndex={-1}
            className="docs-why grid gap-x-6 gap-y-1 border-subtle py-3 outline-none not-last:border-b sm:grid-cols-[260px_1fr]"
          >
            <span className="type-docs-small text-fg-secondary">{q}</span>
            <span className="type-docs-h4 text-fg-primary">{a}</span>
          </li>
        ))}
      </ol>
      {done ? (
        <Result tone="success" title={chain.title}>
          {chain.body}
        </Result>
      ) : (
        <button type="button" onClick={ask} className={buttonClass("secondary", "self-start")}>
          Ask why again
        </button>
      )}
    </>
  );
}
