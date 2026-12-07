"use client";

import { Check, Copy, TriangleAlert } from "lucide-react";
import { useEffect, useId, useState } from "react";

import { buttonClass } from "../button-styles";
import { PlaygroundShell } from "./shell";

/** Problem-statement playground (5W2H → D2 sentence). Seven fields with the bracket example,
 *  a live preview, three checks that flag the field they're about, Copy and Reset. */
const FIELDS = [
  ["what", "What", "What is wrong, on which part?", "Cracks on bracket BRK-220"],
  ["where", "Where", "Where was it found, and where was it made?", "Found at the customer; made on Line 3, press station ST20"],
  ["when", "When", "When did it start, and at what point in the process?", "Parts pressed after the die change at 21:55 on 20 November"],
  ["who", "Who", "Who found it, and who is affected?", "Found by the customer's incoming inspection; the customer is affected"],
  ["why", "Why", "Why is it a problem? (the impact, not the cause)", "A cracked bracket can break in use, so every suspect part must be found"],
  ["how", "How", "How does it show up?", "A visible crack; parts passed the plant's visual crack check"],
  ["howMany", "How many", "How many parts, and is it growing?", "37 parts rejected so far, out of 480 pressed after the die change"],
] as const;

type Key = (typeof FIELDS)[number][0];
type Values = Record<Key, string>;
const EXAMPLE = Object.fromEntries(FIELDS.map(([k, , , v]) => [k, v])) as Values;

const MONTH = "(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*";
const HAS_DATE = new RegExp(`\\b(\\d{1,2}\\s+${MONTH}|${MONTH}\\s+\\d{1,2}|\\d{1,2}[./-]\\d{1,2}([./-]\\d{2,4})?)\\b`, "i");
const PROCESS_POINT = /\b(after|before|during|since|while|at the|change|press|pressing|shift|inspection|start-?up|assembly|weld|test)/i;

function checks(v: Values): { field: Key; text: string }[] {
  const out: { field: Key; text: string }[] = [];
  if (!/\d/.test(v.howMany)) out.push({ field: "howMany", text: "How many has no number." });
  if (/\b(because|due to|caused by)\b/i.test(v.why)) out.push({ field: "why", text: "Why names a cause. Describe the impact instead." });
  if (HAS_DATE.test(v.when) && !PROCESS_POINT.test(v.when)) out.push({ field: "when", text: "When has a date but no process point." });
  return out;
}

const lower = (s: string) => (s ? s[0]?.toLowerCase() + s.slice(1) : s);
const trimDot = (s: string) => s.trim().replace(/[.;]+$/, "");

/** Template (logged in decisions.md): "What (where). When. How; how many. Who; why." */
function statement(v: Values): string {
  const t = Object.fromEntries(FIELDS.map(([k]) => [k, trimDot(v[k])])) as Values;
  const parts = [
    t.what && `${t.what}${t.where ? ` (${lower(t.where)})` : ""}.`,
    t.when && `${t.when}.`,
    (t.how || t.howMany) && `${[t.how, lower(t.howMany)].filter(Boolean).join("; ")}.`,
    (t.who || t.why) && `${[t.who, lower(t.why)].filter(Boolean).join("; ")}.`,
  ];
  return parts.filter(Boolean).join(" ");
}

export function ProblemStatement() {
  const [values, setValues] = useState<Values>(EXAMPLE);
  const [copied, setCopied] = useState(false);
  const base = useId();
  const flagged = checks(values);
  const text = statement(values);

  useEffect(() => {
    if (!copied) return;
    const t = setTimeout(() => setCopied(false), 1600);
    return () => clearTimeout(t);
  }, [copied]);

  return (
    <PlaygroundShell kind="5W2H" title="Write a problem statement anyone could check" caption="Figure 1 · The bracket problem as 5W2H. Change any answer and watch the D2 statement.">
      <div className="flex flex-col gap-4">
        {FIELDS.map(([key, label, hint]) => {
          const issue = flagged.find((f) => f.field === key);
          const id = `${base}-${key}`;
          return (
            <div key={key} className="flex flex-col gap-2 sm:flex-row sm:gap-4">
              <label htmlFor={id} className="flex shrink-0 flex-col sm:w-44">
                <span className="type-docs-small-strong text-fg-primary">{label}</span>
                <span className="type-docs-caption text-fg-muted">{hint}</span>
              </label>
              <div className="flex min-w-0 flex-1 flex-col gap-1">
                <input
                  id={id}
                  value={values[key]}
                  onChange={(e) => setValues((v) => ({ ...v, [key]: e.target.value }))}
                  aria-invalid={issue ? true : undefined}
                  aria-describedby={issue ? `${id}-issue` : undefined}
                  className={`min-h-10 w-full rounded-input border bg-canvas px-3 type-docs-small text-fg-primary [[data-density=floor]_&]:min-h-docs-target ${
                    issue ? "border-warning-border" : "border-control"
                  }`}
                />
                {issue ? (
                  <p id={`${id}-issue`} className="!m-0 flex items-center gap-1.5 type-docs-caption text-warning-fg">
                    <TriangleAlert aria-hidden size={14} strokeWidth={1.5} />
                    {issue.text}
                  </p>
                ) : null}
              </div>
            </div>
          );
        })}
      </div>

      <div className="flex flex-col gap-2 rounded-button border border-subtle bg-canvas p-4">
        <p className="!m-0 type-label text-fg-muted">Your D2 statement</p>
        <p className="!m-0 text-[17px] leading-[26px] text-fg-primary" aria-live="polite">
          {text || "Fill in the fields to build the statement."}
        </p>
      </div>

      <div className="flex flex-wrap gap-3">
        <button
          type="button"
          className={buttonClass("secondary", "gap-2")}
          onClick={() => {
            void navigator.clipboard?.writeText(text).then(() => setCopied(true), () => undefined);
          }}
        >
          {copied ? <Check aria-hidden size={16} strokeWidth={1.5} /> : <Copy aria-hidden size={16} strokeWidth={1.5} />}
          <span aria-live="polite">{copied ? "Copied" : "Copy"}</span>
        </button>
        <button type="button" className={buttonClass("ghost")} onClick={() => setValues(EXAMPLE)}>
          Reset to the example
        </button>
      </div>
    </PlaygroundShell>
  );
}
