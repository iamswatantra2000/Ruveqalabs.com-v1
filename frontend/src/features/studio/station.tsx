"use client";

import { ArrowLeft, ArrowRight, TriangleAlert, X } from "lucide-react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useMemo, useRef, useState } from "react";

import { StudioCrumbs } from "./crumbs";
import { KindIcon, kindName } from "./kinds";
import { columnsFor, picture, STEP_H, STEP_W } from "./picture";
import { btn, Source } from "@/features/ncr/flow-ui";
import type { StudioFinding, StudioStation, StudioStep, StudioUse } from "@/lib/api/types";

const TABS = ["What it does", "Data", "Rules", "Screen"] as const;
type Tab = (typeof TABS)[number];

const HOW: Record<StudioUse["how"], string> = { set: "gives it a value", add: "adds to it", back: "sets it back to zero", read: "looks at it" };

/** One station's process: the picture on the left, one step at a time on the right. A person can
 *  walk through it with "Next step", click any step, or follow one value through the process. */
export function StationView({ st, start }: { st: StudioStation; start: string | null }) {
  const router = useRouter();
  const [columns, setColumns] = useState(4);
  const pic = useMemo(() => picture(st.steps, st.links, columns), [st, columns]);
  const [at, setAt] = useState(() => Math.max(0, st.steps.findIndex((s) => s.id === start)));
  const [tab, setTab] = useState<Tab>("What it does");
  const [value, setValue] = useState<string | null>(null);
  const canvas = useRef<HTMLDivElement>(null);

  // The next lower version, so Compare opens with a pair that makes sense.
  const older = st.versions[st.versions.findIndex((v) => v.id === st.version.id) + 1];
  const step = st.steps[at]!; // a station always has a step (the reader refuses an empty one)
  const followed = st.values.find((v) => v.name === value) ?? null;
  const uses = followed ? [...followed.changed_by, ...followed.used_by] : [];
  const byId = new Map(st.steps.map((s, i) => [s.id, i]));

  function show(i: number) {
    setValue(null);
    setAt(i);
    setTab("What it does");
  }
  const jump = (id: string) => show(byId.get(id) ?? 0);

  // As many steps to a row as fit, so nothing hides beside the panel on a tablet.
  useEffect(() => {
    const box = canvas.current;
    if (!box) return;
    const watch = new ResizeObserver(() => setColumns(columnsFor(box.clientWidth)));
    watch.observe(box);
    return () => watch.disconnect();
  }, []);

  // Keep the step in the address (a link opens the same step) and in view.
  useEffect(() => {
    const url = new URL(window.location.href);
    url.searchParams.set("step", step.id);
    window.history.replaceState(window.history.state, "", url);
    const box = canvas.current;
    const p = pic.steps[at];
    if (box && p && (p.x < box.scrollLeft || p.x + STEP_W > box.scrollLeft + box.clientWidth || p.y < box.scrollTop || p.y + STEP_H > box.scrollTop + box.clientHeight)) {
      box.scrollTo({ left: p.x - 80, top: p.y - 80, behavior: window.matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth" });
    }
  }, [at, pic, step.id]);

  const nextProblem = () => {
    const spots = [...new Set(st.findings.map((f) => byId.get(f.step_id) ?? 0))];
    show(spots.find((i) => i > at) ?? spots[0] ?? 0);
  };

  return (
    <div className="flex h-[calc(100dvh-72px)] min-h-[600px] flex-col">
      <header className="flex shrink-0 flex-wrap items-center gap-x-4 gap-y-2 border-b border-default px-8 py-5">
        <div className="flex flex-col gap-0.5">
          <StudioCrumbs items={[{ label: `Line ${st.line}`, href: "/studio/lines" }, { label: `${st.code} ${st.name}` }]} />
          <h1 className="st-title text-fg-primary">{st.name}</h1>
        </div>
        {st.versions.length > 1 ? (
          <label className="self-end">
            <span className="sr-only">Version</span>
            <select className="pt-field h-9! w-auto! rounded-full! type-body-sm" value={st.version.id} onChange={(e) => router.push(`/studio/stations/${st.process_id}?version=${e.target.value}`)}>
              {st.versions.map((v) => (
                <option key={v.id} value={v.id}>
                  Version {v.number} · {v.file_name}
                </option>
              ))}
            </select>
          </label>
        ) : (
          <span className="mb-1.5 self-end rounded-full bg-sunken px-3 py-1 type-caption font-medium text-fg-secondary">Version {st.version.number}</span>
        )}
        {st.findings.length > 0 ? (
          <button type="button" onClick={nextProblem} className="mb-0.5 flex h-9 items-center gap-2 self-end rounded-full border border-warning-border bg-warning-bg px-3.5 type-body-sm font-medium text-warning-fg">
            <TriangleAlert aria-hidden size={16} strokeWidth={1.75} />
            {st.findings.length === 1 ? "1 thing to look at" : `${st.findings.length} things to look at`}
          </button>
        ) : (
          <span className="mb-1.5 self-end rounded-full border border-success-border bg-success-bg px-3 py-1 type-caption font-medium text-success-fg">✓ Nothing looks wrong</span>
        )}
        <Link href={`/studio/stations/${st.process_id}/compare${st.versions.length > 1 ? `?after=${st.version.id}${older ? `&before=${older.id}` : ""}&choose=1` : ""}`} className={`${btn.ghostSm} ml-auto`}>
          Compare versions
        </Link>
      </header>

      <div className="flex min-h-0 flex-1">
        <section aria-label="Process picture" className="flex min-w-0 flex-1 flex-col">
          <div ref={canvas} className="st-canvas flex flex-1">
            <div className="relative m-auto shrink-0" style={{ width: pic.width, height: pic.height }}>
              <svg aria-hidden width={pic.width} height={pic.height} className="absolute inset-0">
                <defs>
                  <marker id="st-arrow" viewBox="0 0 8 8" refX="7.5" refY="4" markerWidth="8" markerHeight="8" markerUnits="userSpaceOnUse" orient="auto-start-reverse">
                    <path d="M0 0 8 4 0 8Z" className="fill-[var(--fg-muted)]" />
                  </marker>
                </defs>
                {pic.edges.map((e) => (
                  <path key={e.key} d={e.path} className="st-edge" data-main={e.main} markerEnd="url(#st-arrow)" />
                ))}
              </svg>
              {pic.edges.map(
                (e) =>
                  e.label && (
                    <span key={e.key} className="absolute -translate-x-1/2 -translate-y-1/2 rounded-full bg-canvas px-1.5 type-caption whitespace-nowrap text-fg-muted" style={{ left: e.at[0], top: e.at[1] }}>
                      {e.label}
                    </span>
                  ),
              )}
              <ol>
                {st.steps.map((s, i) => {
                  const p = pic.steps[i]!;
                  const mine = uses.filter((u) => u.step_id === s.id);
                  const state = followed ? (mine.length ? "related" : "quiet") : i === at ? "selected" : "plain";
                  const wrong = st.findings.some((f) => f.step_id === s.id);
                  return (
                    <li key={s.id}>
                      <button
                        type="button"
                        className="st-step"
                        data-state={state}
                        aria-current={!followed && i === at ? "step" : undefined}
                        aria-label={`Step ${i + 1}: ${s.title}. ${kindName(s.kind)}${wrong ? ". Something to look at" : ""}`}
                        title={kindName(s.kind)}
                        style={{ left: p.x, top: p.y, width: STEP_W, height: STEP_H }}
                        onClick={() => show(i)}
                      >
                        <span className={state === "selected" || state === "related" ? "text-accent-fg" : "text-fg-secondary"}>
                          <KindIcon kind={s.kind} />
                        </span>
                        <span className="flex min-w-0 flex-col">
                          <span className="truncate type-body-sm font-semibold text-fg-primary">{s.title}</span>
                          <span className="truncate type-caption text-fg-muted">{mine[0] ? HOW[mine[0].how] : s.detail}</span>
                        </span>
                        {wrong && <TriangleAlert aria-hidden size={16} strokeWidth={2} className="ml-auto shrink-0 text-warning-fg" />}
                      </button>
                    </li>
                  );
                })}
              </ol>
            </div>
          </div>
          {st.values.length > 0 && (
            <div className="flex shrink-0 flex-wrap items-center gap-2 border-t border-subtle px-8 py-4">
              <span className="mr-1 type-body-sm text-fg-muted">Follow a value</span>
              {st.values.map((v) => (
                <button key={v.name} type="button" aria-pressed={value === v.name} className="st-tab bg-sunken" onClick={() => setValue(value === v.name ? null : v.name)}>
                  {v.label}
                </button>
              ))}
            </div>
          )}
        </section>

        <aside aria-label={followed ? `Value: ${followed.label}` : `Step: ${step.title}`} className="flex w-[340px] shrink-0 flex-col border-l xl:w-[400px] border-default bg-surface">
          <div className="flex flex-1 flex-col gap-5 overflow-y-auto px-6 py-7 xl:px-8">
            {st.not_read.length > 0 && (
              <details className="rounded-[12px] border border-warning-border bg-warning-bg px-4 py-3 type-body-sm text-warning-fg">
                <summary className="cursor-pointer font-semibold">Studio didn&apos;t understand {st.not_read.length === 1 ? "one part" : `${st.not_read.length} parts`} of this station</summary>
                <ul className="mt-2 flex list-disc flex-col gap-1 pl-4 text-fg-primary">
                  {st.not_read.map((x) => (
                    <li key={x}>{x}</li>
                  ))}
                </ul>
              </details>
            )}
            {followed ? (
              <>
                <div className="flex items-start justify-between gap-4">
                  <h2 className="st-heading text-fg-primary">{followed.label}</h2>
                  <button type="button" aria-label="Stop following this value" onClick={() => setValue(null)} className="-mt-1.5 -mr-2 flex size-9 items-center justify-center rounded-full text-fg-muted hover:bg-sunken hover:text-fg-primary">
                    <X aria-hidden size={18} strokeWidth={1.75} />
                  </button>
                </div>
                <p className="st-body text-fg-secondary">
                  {followed.unit ? `A ${followed.type}, in ${followed.unit}.` : `A ${followed.type}.`} The lit steps are the ones that use it.
                </p>
                <Uses title="Changed by" uses={followed.changed_by} st={st} onOpen={jump} none="No step gives it a value." />
                <Uses title="Used by" uses={followed.used_by} st={st} onOpen={jump} none="No step uses it in this process." />
                <Findings items={st.findings.filter((f) => f.value === followed.name)} />
              </>
            ) : (
              <StepPanel st={st} step={step} tab={tab} onTab={setTab} onValue={setValue} onOpen={jump} />
            )}
          </div>
          <footer className="flex shrink-0 items-center justify-between gap-3 border-t border-subtle px-6 py-4 xl:px-8">
            {followed ? (
              <button type="button" className={btn.ghostSm} onClick={() => setValue(null)}>
                Back to the steps
              </button>
            ) : (
              <>
                <button type="button" className={btn.ghostSm} disabled={at === 0} onClick={() => show(at - 1)} aria-label="Previous step" style={at === 0 ? { opacity: 0.4 } : undefined}>
                  <ArrowLeft aria-hidden size={16} strokeWidth={2} />
                </button>
                <span className="tnum type-body-sm text-fg-muted" aria-live="polite">
                  Step {at + 1} of {st.steps.length}
                </span>
                {at < st.steps.length - 1 ? (
                  <button type="button" className={btn.primarySm} onClick={() => show(at + 1)}>
                    Next step <ArrowRight aria-hidden size={16} strokeWidth={2} className="pt-arrow" />
                  </button>
                ) : (
                  <Link href="/studio/lines" className={btn.primarySm}>
                    All stations
                  </Link>
                )}
              </>
            )}
          </footer>
        </aside>
      </div>
    </div>
  );
}

/** Rules read in the order people think: which value, its limits, then what happens. */
const ORDER = ["value", "min", "max", "equals", "when", "on_pass", "on_fail"];
const place = (k: string) => (ORDER.includes(k) ? ORDER.indexOf(k) : ORDER.length);

function StepPanel({ st, step, tab, onTab, onValue, onOpen }: { st: StudioStation; step: StudioStep; tab: Tab; onTab: (t: Tab) => void; onValue: (name: string) => void; onOpen: (id: string) => void }) {
  const label = (name: string) => st.values.find((v) => v.name === name)?.label ?? name;
  const settings = Object.entries(step.settings).sort(([a], [b]) => place(a) - place(b));
  const nexts = st.links.filter((k) => k.source === step.id);
  return (
    <>
      <div className="flex flex-col gap-1">
        <p className="type-body-sm text-fg-muted">
          {kindName(step.kind)} · <span title="The step's name in your MES">{step.id}</span>
        </p>
        <h2 className="st-heading text-fg-primary">{step.title}</h2>
      </div>
      <div role="tablist" aria-label="About this step" className="-ml-1 flex gap-0.5">
        {TABS.map((t) => (
          <button key={t} type="button" role="tab" id={`tab-${t}`} aria-selected={tab === t} aria-controls="step-panel" className="st-tab" onClick={() => onTab(t)}>
            {t}
          </button>
        ))}
      </div>
      <div role="tabpanel" id="step-panel" aria-labelledby={`tab-${tab}`} className="flex flex-col gap-5">
        {tab === "What it does" && (
          <>
            <p className="st-body text-fg-primary">{step.says.join(" ")}</p>
            {nexts.length > 0 ? (
              <div className="flex flex-col gap-2">
                <h3 className="type-body-sm text-fg-muted">What comes next</h3>
                <ul className="flex flex-col gap-1.5">
                  {nexts.map((k) => (
                    <li key={`${k.target}${k.when}`} className="type-body-sm text-fg-primary">
                      {k.when === "always" ? nexts.length > 1 && <span className="text-fg-secondary">Otherwise: </span> : <span className="text-fg-secondary">{k.when === "pass" ? "If it passes: " : k.when === "fail" ? "If it fails: " : `${k.when.charAt(0).toUpperCase()}${k.when.slice(1)}: `}</span>}
                      <button type="button" onClick={() => onOpen(k.target)} className="font-semibold text-accent-fg hover:underline">
                        {st.steps.find((s) => s.id === k.target)?.title}
                      </button>
                    </li>
                  ))}
                </ul>
              </div>
            ) : (
              <p className="type-body-sm text-fg-muted">The process ends here.</p>
            )}
            <Findings items={st.findings.filter((f) => f.step_id === step.id)} />
          </>
        )}
        {tab === "Data" &&
          (step.reads.length + step.writes.length === 0 ? (
            <p className="st-body text-fg-secondary">This step doesn&apos;t use or change any value.</p>
          ) : (
            (
              [
                ["Uses", step.reads],
                ["Changes", step.writes],
              ] as const
            ).map(
              ([title, names]) =>
                names.length > 0 && (
                  <div key={title} className="flex flex-col gap-2">
                    <h3 className="type-body-sm text-fg-muted">{title}</h3>
                    <div className="flex flex-wrap gap-2">
                      {names.map((n) => (
                        <button key={n} type="button" onClick={() => onValue(n)} title="Follow this value" className="rounded-[6px] hover:underline">
                          <Source>{label(n)}</Source>
                        </button>
                      ))}
                    </div>
                  </div>
                ),
            )
          ))}
        {tab === "Rules" &&
          (settings.length === 0 ? (
            <p className="st-body text-fg-secondary">This step has no settings.</p>
          ) : (
            <>
              <h3 className="type-body-sm text-fg-muted">As written in your MES</h3>
              <dl className="flex flex-col gap-3 rounded-[12px] bg-sunken px-4 py-3.5 type-body-sm">
                {settings.map(([k, v]) => (
                  <div key={k} className="flex gap-3">
                    <dt className="w-20 shrink-0 text-fg-muted">{k}</dt>
                    <dd className="min-w-0 break-words text-fg-primary">{v}</dd>
                  </div>
                ))}
              </dl>
            </>
          ))}
        {tab === "Screen" &&
          (step.operator_sees ? (
            <>
              <h3 className="type-body-sm text-fg-muted">What the operator reads</h3>
              <p className="rounded-[16px] bg-sunken px-6 py-8 text-center st-heading text-fg-primary">{step.operator_sees}</p>
            </>
          ) : (
            <p className="st-body text-fg-secondary">{step.settings.message ? `Shows message ${step.settings.message}. Its text isn't in this file.` : "The operator sees nothing at this step."}</p>
          ))}
      </div>
    </>
  );
}

function Findings({ items }: { items: StudioFinding[] }) {
  return items.map((f) => (
    <div key={f.kind + f.step_id} className="flex gap-3 rounded-[12px] border border-warning-border bg-warning-bg px-4 py-3.5 type-body-sm">
      <TriangleAlert aria-hidden size={18} strokeWidth={1.75} className="mt-px shrink-0 text-warning-fg" />
      <div className="flex flex-col gap-0.5">
        <p className="font-semibold text-warning-fg">{f.title}</p>
        <p className="text-fg-primary">{f.body}</p>
      </div>
    </div>
  ));
}

function Uses({ title, uses, st, onOpen, none }: { title: string; uses: StudioUse[]; st: StudioStation; onOpen: (id: string) => void; none: string }) {
  return (
    <div className="flex flex-col gap-2">
      <h3 className="type-body-sm text-fg-muted">{title}</h3>
      {uses.length === 0 && <p className="type-body-sm text-fg-primary">{none}</p>}
      <ul className="flex flex-col gap-2">
        {uses.map((u) => (
          <li key={u.step_id + u.how} className="flex items-center gap-2.5 type-body-sm text-fg-primary">
            <button type="button" onClick={() => onOpen(u.step_id)} title="Open this step" className="rounded-[6px] hover:underline">
              <Source>{st.steps.find((s) => s.id === u.step_id)?.title}</Source>
            </button>
            {HOW[u.how]}
          </li>
        ))}
      </ul>
    </div>
  );
}
