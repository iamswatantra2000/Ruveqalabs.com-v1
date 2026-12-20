"use client";

import Link from "next/link";
import { useState } from "react";

import { Instruction } from "./parts";
import { CASE_STEPS, stepHref } from "./steps";

const LINES = [
  { name: "The problem", says: "14 brackets cracked at the bend.", step: 0, why: "The customer’s message, turned into facts anyone can check." },
  { name: "What we blocked", says: "1,246 parts, wherever they were.", step: 1, why: "The report gives the first and last serial number, and why the range starts there." },
  { name: "Why it happened", says: "A checklist didn’t ask for the bend after a regrind.", step: 2, why: "It also says why the cracks weren’t caught. Customers look for both." },
  { name: "What we changed", says: "Two fixes: the die check and the crack check.", step: 3, why: "Each fix removes one root cause." },
  { name: "How we know it worked", says: "4 weeks, press force inside limits, no cracks.", step: 3, why: "“Done” is not enough. The customer wants proof that it worked." },
] as const;

/** Step 5: the 8D report as five lines, each traced back to the step it came from. */
export function Report() {
  const [picked, setPicked] = useState(1);
  const line = LINES[picked]!;
  return (
    <>
      <Instruction>Select a line to see where it comes from.</Instruction>
      <div className="grid items-start gap-6 md:grid-cols-[1fr_340px] md:gap-10">
        <ul className="flex flex-col gap-1">
          {LINES.map((l, i) => (
            <li key={l.name}>
              <button
                type="button"
                aria-pressed={i === picked}
                onClick={() => setPicked(i)}
                className={`flex w-full flex-col gap-0.5 rounded-[10px] px-4 py-2.5 text-left transition-colors duration-fast ${i === picked ? "bg-accent-subtle" : "hover:bg-sunken"}`}
              >
                <span className={`type-docs-small ${i === picked ? "text-accent-fg" : "text-fg-secondary"}`}>{l.name}</span>
                <span className="type-docs-h4 text-fg-primary">{l.says}</span>
              </button>
            </li>
          ))}
        </ul>
        <div role="status" className="flex flex-col gap-3 rounded-xl border border-subtle p-6">
          <Link href={stepHref(CASE_STEPS[line.step]!.slug)} className="self-start rounded-input type-docs-small-strong text-accent-fg hover:underline">
            From step {line.step + 1}
          </Link>
          <p className="type-docs-body text-fg-primary">{line.why}</p>
        </div>
      </div>
    </>
  );
}
