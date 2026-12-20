"use client";

import { ArrowRight, CircleCheck, CircleX } from "lucide-react";
import { Fragment, useState } from "react";

import { Bracket, Result } from "./parts";

function outcome(die: boolean, check: boolean): ["info" | "success", string, string] {
  if (die && check) return ["success", "Both gaps are closed.", "Now prove it: 4 weeks with the press force inside its limits and no cracks found."];
  if (die) return ["info", "The press is fixed, but the check is still weak.", "The next problem, whatever it is, could get through the same way."];
  if (check) return ["info", "Cracks are caught, but the press still makes them.", "The plant scraps parts every day. Fix the place where the cracks begin too."];
  return ["info", "Both gaps are open.", "Blocking parts protects the customer today. The press can still make cracked ones tomorrow."];
}

/** Step 4: one fix for each root cause, and what the line does with each. */
export function Fix() {
  const [die, setDie] = useState(false);
  const [check, setCheck] = useState(false);
  const [tone, title, body] = outcome(die, check);
  const safe = die || check;
  const nodes = [
    { name: "Press", ok: die, says: die ? "Makes good parts" : "Makes cracked parts" },
    { name: "Crack check", ok: check, says: check ? "Catches cracks" : "Misses cracks" },
    { name: "Customer", ok: safe, says: safe ? "Gets good parts" : "Gets cracked parts" },
  ];
  return (
    <>
      <div className="flex flex-col gap-1">
        <Switch on={die} onChange={setDie}>
          Correct the die, and check the bend after every regrind
        </Switch>
        <Switch on={check} onChange={setCheck}>
          Only certified people do the crack check, and they don’t run the press too
        </Switch>
      </div>
      <ol className="flex flex-col items-stretch gap-3 sm:flex-row sm:items-center">
        {nodes.map(({ name, ok, says }, i) => (
          <Fragment key={name}>
            {i > 0 && (
              <li aria-hidden className="flex justify-center text-fg-secondary max-sm:rotate-90">
                <ArrowRight size={16} strokeWidth={1.5} />
              </li>
            )}
            <li className={`flex flex-1 flex-col items-center gap-3 rounded-xl border py-6 transition-colors duration-base ${ok ? "border-success-border bg-success-bg" : "border-danger-border bg-danger-bg"}`}>
              <span aria-hidden className="flex h-6 items-center gap-2.5">
                {name === "Crack check" ? (
                  ok ? <CircleCheck size={20} strokeWidth={1.5} className="text-success-fg" /> : <CircleX size={20} strokeWidth={1.5} className="text-danger-fg" />
                ) : (
                  [0, 1, 2, 3].map((k) => <Bracket key={k} kind={!ok && k % 2 ? "returned" : "suspect"} />)
                )}
              </span>
              <span className="flex flex-col items-center gap-0.5">
                <span className="type-docs-h4 text-fg-primary">{name}</span>
                <span className={`type-docs-small ${ok ? "text-success-fg" : "text-danger-fg"}`}>{says}</span>
              </span>
            </li>
          </Fragment>
        ))}
      </ol>
      <Result tone={tone} title={title}>
        {body}
      </Result>
    </>
  );
}

function Switch({ on, onChange, children }: { on: boolean; onChange: (v: boolean) => void; children: string }) {
  return (
    <button type="button" role="switch" aria-checked={on} onClick={() => onChange(!on)} className="flex min-h-12 items-center gap-4 rounded-input text-left type-docs-body text-fg-primary">
      <span aria-hidden className={`flex h-7 w-12 shrink-0 items-center rounded-full border px-[3px] transition-colors duration-base ${on ? "border-accent-bg bg-accent-bg" : "border-control"}`}>
        <span className={`size-5 rounded-full transition-transform duration-base ease-docs-out motion-reduce:transition-none ${on ? "translate-x-5 bg-fg-on-accent" : "bg-control"}`} />
      </span>
      {children}
    </button>
  );
}
