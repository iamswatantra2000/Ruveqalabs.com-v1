"use client";

import { Check, CircleAlert, History, X } from "lucide-react";
import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";

import { ActionBar, Cite, PreviewBanner, PreviewHeader, StageNav } from "./preview-parts";
import { AiSparkle, Button, ButtonLink } from "@/components/ui/button";

type Cause = {
  id: number;
  title: string;
  confidence: "High" | "Medium";
  why: React.ReactNode;
  sources: string[];
  state: "confirmed" | "pending" | "dismissed";
};

const CAUSES: Cause[] = [
  {
    id: 1,
    title: "Press force at ST20 ran above the upper limit",
    confidence: "High",
    why: (
      <>
        Every returned serial was pressed above 195 kN at ST20 <Cite>process_parameters · ST20</Cite>, against a 160–195 kN limit <Cite>master limits</Cite>.
      </>
    ),
    sources: ["process_parameters", "master limits"],
    state: "confirmed",
  },
  {
    id: 2,
    title: "Die T-42 after the 18 Nov regrind",
    confidence: "High",
    why: (
      <>
        The over-force run starts at the T-42 die change on 18 Nov <Cite>equipment_events · ST20</Cite>; parts before it are in limit <Cite>process_parameters</Cite>.
      </>
    ),
    sources: ["equipment_events", "process_parameters"],
    state: "confirmed",
  },
  {
    id: 3,
    title: "OP29 ran ST30 without a valid certificate",
    confidence: "Medium",
    why: (
      <>
        OP29 signed on at ST30 for the suspect shift <Cite>production_events · ST30</Cite>; their press certificate expired on 15 Nov <Cite>operator_certification</Cite>.
      </>
    ),
    sources: ["production_events", "operator_certification"],
    state: "pending",
  },
];

const SERIALS = [
  { serial: "BRK220-L3-0047812", station: "ST30", operator: "OP29", at: "20 Nov, 22:14" },
  { serial: "BRK220-L3-0047836", station: "ST30", operator: "OP29", at: "20 Nov, 22:41" },
  { serial: "BRK220-L3-0047901", station: "ST30", operator: "OP29", at: "20 Nov, 23:58" },
];

/** Find cause (Figma 25:1637): ranked causes with evidence, confirm or dismiss, then draft the 8D. */
export function FindCausePreview() {
  const router = useRouter();
  const [causes, setCauses] = useState(CAUSES);
  const [open, setOpen] = useState(3);
  const confirmed = causes.filter((c) => c.state === "confirmed").length;
  const selected = causes.find((c) => c.id === open);

  const decide = (id: number, state: Cause["state"]) => setCauses((cs) => cs.map((c) => (c.id === id ? { ...c, state } : c)));

  useEffect(() => {
    function onKey(e: KeyboardEvent) {
      if ((e.metaKey || e.ctrlKey) && e.key === "Enter" && confirmed > 0) router.push("/preview/8d/write-8d");
    }
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [confirmed, router]);

  return (
    <div className="flex flex-col gap-7">
      <PreviewBanner />
      <PreviewHeader
        actions={
          <Button variant="ghost" icon={<History aria-hidden size={16} strokeWidth={1.75} />}>
            History
          </Button>
        }
      />
      <StageNav current={1} />

      <div className="flex items-start gap-6">
        <div className="flex min-w-0 flex-1 flex-col gap-4">
          <section className="flex gap-3 rounded-[12px] border border-ai-border bg-ai-bg p-5">
            <AiSparkle size={18} />
            <div className="flex flex-col gap-1">
              <h2 className="type-body font-semibold text-ai-fg">Copilot read the MES data for the suspect range</h2>
              <p className="type-body-sm text-fg-secondary">
                Three causes fit the evidence. Two are confirmed; one needs your call. Each claim links to the rows behind it.
              </p>
            </div>
          </section>

          <ol className="flex flex-col gap-3">
            {causes.map((c) => (
              <li key={c.id}>
                <article
                  className={`app-card flex flex-col gap-3 p-5 duration-fast ${open === c.id ? "border-accent-bg" : "hover:border-default"} ${c.state === "dismissed" ? "opacity-60" : ""}`}
                >
                  <div className="flex items-start gap-3">
                    <span className="flex size-7 shrink-0 items-center justify-center rounded-full bg-sunken font-mono type-caption text-fg-secondary">#{c.id}</span>
                    <div className="flex min-w-0 flex-1 flex-col gap-1.5">
                      <button type="button" onClick={() => setOpen(c.id)} className="text-left type-title-3 text-fg-primary hover:underline">
                        {c.title}
                      </button>
                      <p className="type-body-sm leading-6 text-fg-secondary">{c.why}</p>
                    </div>
                    <span
                      className={`shrink-0 rounded-full border px-2 type-caption ${
                        c.confidence === "High" ? "border-success-border bg-success-bg text-success-fg" : "border-warning-border bg-warning-bg text-warning-fg"
                      }`}
                    >
                      {c.confidence}
                    </span>
                  </div>
                  <div className="flex items-center gap-2 pl-10">
                    {c.state === "confirmed" ? (
                      <span className="flex items-center gap-1.5 type-body-sm font-medium text-success-fg">
                        <Check aria-hidden size={16} strokeWidth={2.25} /> Confirmed
                      </span>
                    ) : c.state === "dismissed" ? (
                      <span className="type-body-sm text-fg-muted">Dismissed</span>
                    ) : (
                      <>
                        <Button variant="ghost" size="sm" icon={<X aria-hidden size={14} strokeWidth={2} />} onClick={() => decide(c.id, "dismissed")}>
                          Dismiss
                        </Button>
                        <Button size="sm" icon={<Check aria-hidden size={14} strokeWidth={2.25} />} onClick={() => decide(c.id, "confirmed")}>
                          Confirm
                        </Button>
                      </>
                    )}
                    {c.state !== "pending" && (
                      <button type="button" onClick={() => decide(c.id, "pending")} className="ml-auto type-caption text-fg-muted hover:text-fg-primary hover:underline">
                        Undo
                      </button>
                    )}
                  </div>
                </article>
              </li>
            ))}
          </ol>

          <ActionBar>
            <span className="type-body-sm text-fg-secondary">
              <span className="font-semibold text-fg-primary tnum">
                {confirmed} of {causes.length}
              </span>{" "}
              causes confirmed
            </span>
            <span className="ml-auto flex items-center gap-2">
              <kbd className="kbd">⌘↵</kbd>
              <ButtonLink variant="ai" href="/preview/8d/write-8d" aria-disabled={confirmed === 0 ? "true" : undefined}
                onClick={(e) => confirmed === 0 && e.preventDefault()}
              >
                Draft 8D from {confirmed} cause{confirmed === 1 ? "" : "s"}
              </ButtonLink>
            </span>
          </ActionBar>
        </div>

        {selected && (
          <aside aria-label="Evidence" className="app-card sticky top-[calc(var(--app-topbar-h)+24px)] flex w-[372px] shrink-0 flex-col gap-4 p-5 max-xl:hidden">
            <div className="flex items-center justify-between">
              <p className="type-label text-fg-muted">Evidence · cause #{selected.id}</p>
              <button type="button" onClick={() => setOpen(0)} aria-label="Close evidence" className="flex size-7 items-center justify-center rounded-[6px] text-fg-muted hover:bg-sunken hover:text-fg-primary">
                <X aria-hidden size={15} strokeWidth={1.75} />
              </button>
            </div>
            <h3 className="type-title-3 text-fg-primary">{selected.title}</h3>
            {selected.id === 3 && (
              <div className="flex gap-2 rounded-[10px] border border-danger-border bg-danger-bg px-3.5 py-3">
                <CircleAlert aria-hidden size={16} strokeWidth={1.75} className="mt-0.5 shrink-0 text-danger-fg" />
                <p className="type-body-sm text-danger-fg">Press certificate expired 15 Nov; OP29 worked ST30 on 20 Nov.</p>
              </div>
            )}
            <div className="overflow-hidden rounded-[10px] border border-subtle">
              <table className="w-full text-left type-body-sm">
                <caption className="sr-only">Suspect serials for this cause</caption>
                <thead className="bg-sunken type-caption text-fg-muted">
                  <tr>
                    <th scope="col" className="px-3 py-2 font-medium">Serial</th>
                    <th scope="col" className="px-3 py-2 font-medium">Station</th>
                    <th scope="col" className="px-3 py-2 text-right font-medium">At</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-subtle">
                  {SERIALS.map((s) => (
                    <tr key={s.serial}>
                      <td className="px-3 py-2 font-mono text-[11px] text-fg-primary">{s.serial}</td>
                      <td className="px-3 py-2 text-fg-secondary">{selected.id === 3 ? s.station : "ST20"}</td>
                      <td className="px-3 py-2 text-right text-fg-secondary tnum">{s.at}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            <div className="flex flex-wrap gap-1.5">
              {selected.sources.map((s) => (
                <Cite key={s}>{s}</Cite>
              ))}
            </div>
            <Button variant="ai" size="sm" className="self-start" aria-disabled="true" title="Ask the MES arrives with its slice">
              Ask the MES about {selected.id === 3 ? "OP29" : "this cause"}
            </Button>
          </aside>
        )}
      </div>
    </div>
  );
}
