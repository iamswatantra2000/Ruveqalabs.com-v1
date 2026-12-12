"use client";

import { Check, FileText } from "lucide-react";
import { useState } from "react";

import { ActionBar, Cite, PreviewBanner, PreviewHeader, StageNav } from "./preview-parts";
import { AiSparkle, Button } from "@/components/ui/button";

type State = "accepted" | "draft" | "empty";

const SECTIONS: { id: string; title: string; state: State }[] = [
  { id: "D1", title: "Team", state: "accepted" },
  { id: "D2", title: "Problem", state: "accepted" },
  { id: "D3", title: "Containment", state: "accepted" },
  { id: "D4", title: "Root cause", state: "draft" },
  { id: "D5", title: "Corrective actions", state: "draft" },
  { id: "D6", title: "Implement and verify", state: "empty" },
  { id: "D7", title: "Prevent recurrence", state: "empty" },
  { id: "D8", title: "Close and recognise", state: "empty" },
];

const SOURCES = [
  { name: "process_parameters", what: "ST20 press force, 20–21 Nov" },
  { name: "equipment_events", what: "Die T-42 change, 18 Nov" },
  { name: "master limits", what: "ST20 press force 160–195 kN" },
  { name: "production_events", what: "Line 3 route for the returned serials" },
  { name: "Complaint CC-2026-118", what: "14 returned serials, OEM-A" },
];

const DOT: Record<State, string> = {
  accepted: "bg-success-solid",
  draft: "bg-ai-solid",
  empty: "border border-strong bg-transparent",
};

/** Write 8D (Figma 26:1741): D1–D8 outline, the copilot's D4 draft with a source on every
 *  claim, and the sources drawer. */
export function WriteEightDPreview() {
  const [sections, setSections] = useState(SECTIONS);
  const [active, setActive] = useState("D4");
  const accepted = sections.filter((s) => s.state === "accepted").length;
  const d4 = sections.find((s) => s.id === "D4");

  return (
    <div className="flex flex-col gap-7">
      <PreviewBanner />
      <PreviewHeader />
      <StageNav current={2} />

      <div className="grid items-start gap-6 xl:grid-cols-[220px_minmax(0,1fr)_320px]">
        <nav aria-label="8D sections" className="app-card flex flex-col gap-1 p-3 xl:sticky xl:top-[calc(var(--app-topbar-h)+24px)]">
          {sections.map((s) => (
            <button
              key={s.id}
              type="button"
              onClick={() => setActive(s.id)}
              aria-current={active === s.id ? "true" : undefined}
              className="flex h-9 items-center gap-2.5 rounded-[7px] px-2.5 text-left type-body-sm text-fg-secondary duration-fast hover:bg-sunken hover:text-fg-primary aria-[current=true]:bg-sunken aria-[current=true]:font-semibold aria-[current=true]:text-fg-primary"
            >
              <span aria-hidden className={`size-2 shrink-0 rounded-full ${DOT[s.state]}`} />
              <span className="font-mono text-[11px] text-fg-muted">{s.id}</span>
              <span className="truncate">{s.title}</span>
              <span className="sr-only">({s.state})</span>
            </button>
          ))}
          <div className="mt-2 flex flex-col gap-1 border-t border-subtle px-2.5 pt-3 type-caption text-fg-muted">
            <span className="flex items-center gap-2">
              <span aria-hidden className={`size-2 rounded-full ${DOT.accepted}`} /> Accepted
            </span>
            <span className="flex items-center gap-2">
              <span aria-hidden className={`size-2 rounded-full ${DOT.draft}`} /> Copilot draft
            </span>
            <span className="flex items-center gap-2">
              <span aria-hidden className={`size-2 rounded-full ${DOT.empty}`} /> To write
            </span>
          </div>
        </nav>

        <div className="flex min-w-0 flex-col gap-4">
          <article className="app-card flex flex-col gap-5 p-6">
            <header className="flex flex-wrap items-center gap-3">
              <span className="font-mono type-caption text-fg-muted">D4</span>
              <h2 className="type-title-2 text-fg-primary">Root cause</h2>
              {d4?.state === "accepted" ? (
                <span className="flex items-center gap-1 rounded-full border border-success-border bg-success-bg px-2 type-caption text-success-fg">
                  <Check aria-hidden size={12} strokeWidth={2.5} /> Accepted
                </span>
              ) : (
                <span className="flex items-center gap-1 rounded-full border border-ai-border bg-ai-bg px-2 type-caption text-ai-fg">
                  <AiSparkle size={12} /> AI draft
                </span>
              )}
              <Button variant="ai" size="sm" className="ml-auto" aria-disabled="true" title="Regenerating joins with the 8D slice">
                Regenerate
              </Button>
            </header>

            <section className="flex flex-col gap-1.5">
              <h3 className="type-label text-fg-muted">Why it happened</h3>
              <p className="type-body leading-6 text-fg-primary">
                After the die T-42 regrind on 18 Nov <Cite>equipment_events</Cite>, press force at ST20 ran above the 195 kN upper limit <Cite>master limits</Cite>. The over-force
                cracked the bracket at hole 3 <Cite>process_parameters</Cite>.
              </p>
            </section>
            <section className="flex flex-col gap-1.5">
              <h3 className="type-label text-fg-muted">What proves it</h3>
              <p className="type-body leading-6 text-fg-primary">
                All 14 returned serials <Cite>CC-2026-118</Cite> were pressed after the die change, every one above the limit <Cite>process_parameters</Cite>. Parts pressed before 18 Nov
                stayed inside 160–195 kN <Cite>process_parameters</Cite>.
              </p>
            </section>
            <p className="rounded-[10px] border border-dashed border-default px-4 py-3 type-body-sm text-fg-secondary">
              <span className="font-semibold text-fg-primary">Not included:</span> OP29&apos;s expired certificate. It was not confirmed in Find cause, so the copilot left it out.
            </p>
            <div className="flex items-center gap-2 border-t border-subtle pt-4">
              {d4?.state === "accepted" ? (
                <Button variant="ghost" onClick={() => setSections((ss) => ss.map((s) => (s.id === "D4" ? { ...s, state: "draft" } : s)))}>
                  Undo accept
                </Button>
              ) : (
                <Button
                  variant="secondary"
                  icon={<Check aria-hidden size={16} strokeWidth={2.25} />}
                  onClick={() => setSections((ss) => ss.map((s) => (s.id === "D4" ? { ...s, state: "accepted" } : s)))}
                >
                  Accept D4
                </Button>
              )}
              <span className="type-caption text-fg-muted">Editing any sentence keeps its sources.</span>
            </div>
          </article>

          <ActionBar>
            <span className="type-body-sm text-fg-secondary">
              <span className="font-semibold text-fg-primary tnum">{accepted} of 8</span> sections accepted · all 8 before approval
            </span>
            <span className="ml-auto flex items-center gap-2">
              <Button variant="ghost" icon={<FileText aria-hidden size={16} strokeWidth={1.75} />}>
                Preview PDF
              </Button>
              <Button disabled={accepted < 8}>Submit for approval</Button>
            </span>
          </ActionBar>
        </div>

        <aside aria-label="Sources" className="app-card flex flex-col gap-3 p-5 xl:sticky xl:top-[calc(var(--app-topbar-h)+24px)]">
          <p className="type-label text-fg-muted">Sources · D4</p>
          <ul className="flex flex-col gap-2">
            {SOURCES.map((s) => (
              <li key={s.name} className="flex flex-col gap-0.5 rounded-[10px] border border-subtle px-3.5 py-2.5">
                <span className="font-mono text-[11px] text-ai-fg">{s.name}</span>
                <span className="type-body-sm text-fg-secondary">{s.what}</span>
              </li>
            ))}
          </ul>
          <p className="flex items-center gap-1.5 type-caption text-success-fg">
            <Check aria-hidden size={14} strokeWidth={2.25} /> No claim in D4 is without a source.
          </p>
        </aside>
      </div>
    </div>
  );
}
