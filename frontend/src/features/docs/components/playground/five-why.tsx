"use client";

import { Plus, Printer } from "lucide-react";
import { useId, useState } from "react";

import { buttonClass } from "../button-styles";
import { PlaygroundShell } from "./shell";

/** 5-Why playground. A chain of why/because rows with the bracket example; add a why, write the
 *  root cause, print the chain (browser print; only the chain is printed via print: utilities). */
type Row = { why: string; because: string };
const EXAMPLE: Row[] = [
  { why: "Why did the brackets crack?", because: "They were pressed with too much force." },
  { why: "Why was the force too high?", because: "Press force on ST20 rose after the die change at 21:55." },
  { why: "Why did it rise?", because: "The new die was set up differently from the old one." },
  { why: "Why wasn't the rise noticed?", because: "" },
];

export function FiveWhy() {
  const [rows, setRows] = useState<Row[]>(EXAMPLE);
  const [root, setRoot] = useState("");
  const base = useId();
  const update = (i: number, key: keyof Row, value: string) => setRows((rs) => rs.map((r, j) => (j === i ? { ...r, [key]: value } : r)));
  const input = "min-h-10 w-full resize-none rounded-input border border-control bg-canvas px-3 py-2 field-sizing-content type-docs-small text-fg-primary [[data-density=floor]_&]:min-h-docs-target";

  return (
    <PlaygroundShell kind="5-Why" title="Ask why until you reach a cause in the process you can fix" caption="Figure 2 · The occurrence chain for the cracked brackets. Edit any answer or add a why.">
      <p className="!m-0 rounded-button border border-subtle bg-canvas px-4 py-3 type-docs-small text-fg-primary">
        <span className="type-label text-fg-muted">Problem</span> <span className="ml-2">Cracks on BRK-220 from ST20 since the die change at 21:55</span>
      </p>
      <ol className="flex list-none flex-col gap-3 pl-0 [&>li]:mt-0" aria-label="Why chain">
        <li aria-hidden className="hidden grid-cols-[28px_1fr_1fr] gap-3 type-label text-fg-muted sm:grid">
          <span />
          <span>Why?</span>
          <span>Because</span>
        </li>
        {rows.map((r, i) => (
          <li key={i} className="grid grid-cols-[28px_1fr] items-start gap-3 sm:grid-cols-[28px_1fr_1fr]">
            <span className="mt-1.5 flex size-7 items-center justify-center rounded-full border border-control bg-canvas type-docs-button text-fg-secondary">{i + 1}</span>
            <textarea rows={1} aria-label={`Why ${i + 1}`} id={`${base}-w${i}`} value={r.why} onChange={(e) => update(i, "why", e.target.value)} className={input} />
            <textarea
              rows={1}
              aria-label={`Because ${i + 1}`}
              value={r.because}
              placeholder="Because …"
              onChange={(e) => update(i, "because", e.target.value)}
              className={`${input} col-start-2 placeholder:text-fg-muted sm:col-start-3`}
            />
          </li>
        ))}
      </ol>
      <label className="flex flex-col gap-1">
        <span className="type-docs-small-strong text-fg-primary">Root cause</span>
        <input value={root} onChange={(e) => setRoot(e.target.value)} placeholder="A cause in the process you can fix" className={`${input} placeholder:text-fg-muted`} />
      </label>
      <p className="!m-0 type-docs-caption text-fg-muted">
        Back every answer with a fact. Five is a guide, not a rule: stop at a cause in the process you can fix, never at a person.
      </p>
      <div className="flex flex-wrap gap-3 print:hidden">
        <button
          type="button"
          className={buttonClass("ghost", "gap-2")}
          onClick={() => {
            setRows((rs) => [...rs, { why: "", because: "" }]);
            requestAnimationFrame(() => document.getElementById(`${base}-w${rows.length}`)?.focus());
          }}
        >
          <Plus aria-hidden size={16} strokeWidth={1.5} />
          Add a why
        </button>
        <button type="button" className={buttonClass("secondary", "gap-2")} onClick={() => window.print()}>
          <Printer aria-hidden size={16} strokeWidth={1.5} />
          Print the chain
        </button>
        <button
          type="button"
          className={buttonClass("ghost")}
          onClick={() => {
            setRows(EXAMPLE);
            setRoot("");
          }}
        >
          Reset
        </button>
      </div>
    </PlaygroundShell>
  );
}
