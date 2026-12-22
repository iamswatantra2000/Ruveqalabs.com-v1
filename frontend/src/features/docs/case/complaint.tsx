"use client";

import { useState } from "react";

import { Instruction, Result } from "./parts";

const FACTS = {
  what: { text: "cracks at the bend", title: "What is wrong, and where.", body: "Not “bad parts”. The exact place helps the team look at the right machine." },
  many: { text: "14", title: "How many came back.", body: "More could be out there. The next step finds them." },
  part: { text: "BRK-220 brackets", title: "Which part it is.", body: "The part number tells the team which line and which machines to look at." },
  serials: { text: "serial numbers", title: "Exactly which ones.", body: "Each number leads to its own history: when the part was made, and with which tools." },
} as const;
type Fact = keyof typeof FACTS;

/** Step 1: the customer's message, with the four facts that matter. */
export function Complaint() {
  const [picked, setPicked] = useState<Fact>("what");
  const fact = (id: Fact) => (
    <button
      type="button"
      aria-pressed={picked === id}
      onClick={() => setPicked(id)}
      className={`rounded-lg px-2.5 py-1 text-left transition-colors duration-fast ${picked === id ? "bg-accent-bg text-fg-on-accent" : "bg-accent-subtle text-accent-fg hover:text-fg-primary"}`}
    >
      {FACTS[id].text}
    </button>
  );
  return (
    <>
      <Instruction>Select a highlighted fact to see why it matters.</Instruction>
      <div className="flex flex-col gap-3 py-5">
        <p className="type-docs-small text-fg-secondary">From OEM-A</p>
        <div className="type-docs-h3 leading-[46px] text-fg-primary">
          <p>
            We found {fact("what")} on {fact("many")} of your {fact("part")}.
          </p>
          <p>The {fact("serials")} are attached. Please send an 8D by 10 December.</p>
        </div>
      </div>
      <Result tone="info" title={FACTS[picked].title}>
        {FACTS[picked].body}
      </Result>
    </>
  );
}
