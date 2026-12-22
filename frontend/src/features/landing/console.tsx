"use client";

import { ArrowsClockwise, ChartLineUp, ClockCounterClockwise, House, TreeStructure, UploadSimple, WarningDiamond } from "@phosphor-icons/react";
import { Check, Search } from "lucide-react";
import { useCallback, useEffect, useLayoutEffect, useRef, useState } from "react";

import { CALLOUTS, CONSOLE_TABS, D4_DRAFT, LADDER } from "./content";
import { scrollToTarget } from "./landing-motion";
import { AiChip, Citation, Confidence, Logo, StatusChip } from "./parts";

/* 02 Product console (Figma 130:603 desktop, 136:700 mobile): the app itself, on the example NCR.
   The "NCRs and 8Ds" tab is the full console; the other tabs reuse its shell. */

const NAV = [
  { label: "Home", Icon: House },
  { label: "NCRs", Icon: WarningDiamond },
  { label: "Traceability", Icon: TreeStructure },
  { label: "SPC drift", Icon: ChartLineUp },
  { label: "Imports", Icon: UploadSimple },
  { label: "Audit trail", Icon: ClockCounterClockwise },
];
const ACTIVE_NAV: Record<(typeof CONSOLE_TABS)[number]["id"], string> = {
  "8d-copilot": "NCRs",
  "spc-drift": "SPC drift",
  "ask-the-mes": "Traceability",
  "shift-handover": "Home",
};

/** Press force on ST20, 48 points (Figma 130:742). Points after the die change are red. */
const FORCE = "8,150 15.8,148.8 23.7,150.1 31.5,135.9 39.3,138.7 47.1,149.3 55,147 62.8,146.9 70.6,144 78.5,137.4 86.3,148.5 94.1,155.9 102,143.6 109.8,141.4 117.6,136.4 125.4,147.6 133.3,153.6 141.1,140.3 148.9,139.1 156.8,146.5 164.6,146.6 172.4,151 180.3,148.1 188.1,137 195.9,83.7 203.7,85.3 211.6,92.1 219.4,79.9 227.2,72.2 235.1,86 242.9,86.8 250.7,79.1 258.6,79.9 266.4,73.7 274.2,88.3 282,88 289.9,78.9 297.7,80 305.5,75.4 313.4,90.5 321.2,88.9 329,78.6 336.9,80.4 344.7,77.4 352.5,79.6 360.3,89.6 368.2,78.3 376,81.1"
  .split(" ")
  .map((p) => p.split(",").map(Number) as [number, number]);
const CHANGE_X = 195.9;

function ForceChart({ legend = true }: { legend?: boolean }) {
  const before = FORCE.filter(([x]) => x <= CHANGE_X);
  const after = FORCE.filter(([x]) => x >= 188.1);
  const line = (pts: [number, number][]) => pts.map((p) => p.join(",")).join(" ");
  return (
    <div className="flex flex-col gap-2">
      <svg viewBox="0 0 384 200" className="h-auto w-full" role="img" aria-label="Press force on ST20 jumps above the 195 kN limit right after the die T-42 change at 21:55">
        <rect x="0" y="0" width="384" height="96" className="fill-danger-solid" fillOpacity="0.06" />
        <path d="M0 96H384" className="stroke-danger-solid" strokeDasharray="5 4" strokeWidth="1.25" />
        <path d="M0 176H384" className="stroke-strong" />
        <path d={`M${CHANGE_X} 8V176`} className="stroke-ai-fg" strokeDasharray="2 3" strokeWidth="1.25" />
        <polyline points={line(before)} fill="none" className="stroke-accent-fg" strokeWidth="1.5" strokeLinejoin="round" />
        <polyline points={line(after)} fill="none" className="stroke-danger-solid" strokeWidth="1.5" strokeLinejoin="round" />
      </svg>
      {legend && (
        <div className="flex flex-wrap gap-x-4 gap-y-1 font-mono text-[11px] leading-4">
          <span className="text-danger-fg">- - USL 195 kN</span>
          <span className="text-ai-fg">┊ die T-42 change · 21:55</span>
        </div>
      )}
    </div>
  );
}

function Ladder() {
  return (
    <ol aria-label="8D progress: D1 to D3 signed, D4 root cause in progress" className="grid grid-cols-8 gap-1.5">
      {LADDER.map((d, i) => (
        <li key={d} className="flex min-w-0 flex-col gap-1.5">
          <span aria-hidden className={`h-1 overflow-hidden rounded-full ${i < 3 ? "bg-accent-bg" : "lp-bar-empty"}`}>
            {i === 3 && <span className="block h-full w-1/2 bg-ai-solid" />}
          </span>
          <span className={`hidden truncate text-[12px] leading-4 sm:block ${i < 4 ? "text-fg-primary" : "text-fg-muted"}`}>{d}</span>
        </li>
      ))}
    </ol>
  );
}

function DraftCard() {
  const [accepted, setAccepted] = useState(false);
  return (
    <div className={`flex min-w-0 flex-col gap-4 rounded-[18px] p-5 ${accepted ? "border border-default bg-surface" : "lp-ai-card"}`}>
      <div className="flex items-center justify-between gap-2">
        {accepted ? <StatusChip tone="success">D4 signed · you (QE)</StatusChip> : <AiChip>AI draft · D4 root cause</AiChip>}
        <Confidence level={3} word="High" />
      </div>
      <ul className="flex flex-col gap-3.5">
        {D4_DRAFT.map((s) => (
          <li key={s.source} className={`flex flex-col gap-2 ${s.wideOnly ? "hidden lg:flex" : ""}`}>
            <p className="text-[15px] leading-[23px] text-fg-primary lg:text-[17px] lg:leading-[26px]">
              {s.short ? (
                <>
                  <span className="lg:hidden">{s.short}</span>
                  <span className="hidden lg:inline">{s.text}</span>
                </>
              ) : (
                s.text
              )}
            </p>
            <Citation>{s.source}</Citation>
          </li>
        ))}
      </ul>
      <div className="h-px bg-subtle" />
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center lg:flex-col lg:items-stretch xl:flex-row xl:items-center">
        <span className="inline-flex items-center gap-1.5 text-[12px] leading-4 text-fg-secondary">
          {accepted ? <Check aria-hidden size={14} className="text-success-fg" /> : <span aria-hidden className="size-1.5 rounded-full bg-fg-muted" />}
          {accepted ? "Accepted and signed" : "Draft · needs engineer approval"}
        </span>
        <span className="hidden flex-1 sm:block lg:hidden xl:block" />
        {accepted ? (
          <button type="button" onClick={() => setAccepted(false)} className="h-9 rounded-full px-4 text-[13px] font-semibold text-fg-secondary hover:text-fg-primary">
            Undo
          </button>
        ) : (
          <div className="grid grid-cols-2 gap-2 sm:flex">
            <button type="button" className="h-9 rounded-full border border-strong bg-raised px-4 text-[13px] font-semibold text-fg-primary hover:border-fg-muted">
              Edit
            </button>
            <button type="button" onClick={() => setAccepted(true)} className="h-9 rounded-full bg-accent-bg px-3 text-[13px] font-semibold whitespace-nowrap text-fg-on-accent hover:bg-accent-hover sm:px-4">
              Accept and sign
            </button>
          </div>
        )}
      </div>
    </div>
  );
}

function NcrMain() {
  return (
    <>
      <div className="flex flex-col gap-3 sm:flex-row sm:items-start">
        <div className="flex min-w-0 flex-1 flex-col gap-1.5">
          <p className="font-mono text-[11.5px] leading-4 text-fg-muted">NCR-MNS-2026-014 · Example NCR</p>
          <h3 className="font-display text-[19px] leading-[26px] font-semibold tracking-[-0.3px] text-fg-primary lg:text-[24px] lg:leading-8">
            BRK-220 bracket · edge defect after die change
          </h3>
        </div>
        <div className="flex items-center gap-2">
          <StatusChip tone="warning">Investigating</StatusChip>
          <span className="hidden h-8 items-center rounded-full border border-strong px-3.5 text-[13px] font-semibold text-fg-secondary lg:inline-flex">Share</span>
        </div>
      </div>
      <Ladder />
      <p className="font-mono text-[11.5px] leading-4 text-ai-fg sm:hidden">D4 · Root cause in progress</p>
      <div className="grid min-w-0 gap-4 lg:grid-cols-[minmax(0,420fr)_minmax(0,492fr)]">
        <div className="flex min-w-0 flex-col gap-4">
          <div className="flex flex-col gap-3 rounded-[18px] border border-subtle bg-surface p-[18px]">
            <div className="flex items-baseline justify-between gap-2">
              <p className="text-[14px] leading-5 font-semibold text-fg-primary">Press force · ST20</p>
              <p className="font-mono text-[11px] leading-4 text-fg-muted">kN · last 48 h</p>
            </div>
            <div className="hidden sm:block"><ForceChart /></div>
            <div className="sm:hidden"><ForceChart legend={false} /></div>
          </div>
          <div className="hidden flex-col gap-3 rounded-[18px] border border-subtle bg-surface p-[18px] lg:flex">
            <div className="flex items-baseline justify-between gap-2">
              <p className="text-[14px] leading-5 font-semibold text-fg-primary">Suspect range</p>
              <p className="font-mono text-[11px] leading-4 text-fg-secondary">1,246 parts · 3 lots</p>
            </div>
            <div className="relative h-3.5 overflow-hidden rounded-full bg-sunken">
              <span className="lp-suspect absolute inset-y-0 left-[36.5%] w-[60%] rounded-full" />
            </div>
            <div className="flex justify-between font-mono text-[11px] leading-4">
              <span className="text-fg-muted">20 Nov 06:00</span>
              <span className="text-danger-fg">21:55 → now</span>
            </div>
          </div>
        </div>
        <DraftCard />
      </div>
    </>
  );
}

function SpcMain() {
  const pts = [172, 175, 171, 174, 173, 176, 172, 179, 183, 186, 190, 194, 198, 201];
  const x = (i: number) => 24 + i * 47;
  const y = (v: number) => 170 - (v - 160) * 3.4;
  return (
    <>
      <Header id="SPC · ST20 press force · Line 3" title="Press force is creeping up after the die change" chip={<StatusChip tone="warning">Creeping up · 7 loads</StatusChip>} />
      <div className="rounded-[18px] border border-subtle bg-surface p-4">
        <svg viewBox="0 0 660 190" className="h-auto w-full" role="img" aria-label="Press force on ST20 rising toward and above the 195 kN upper limit after 21:55">
          <line x1="0" x2="660" y1={y(195)} y2={y(195)} className="stroke-danger-solid" strokeDasharray="6 5" strokeWidth="1.5" />
          <text x="654" y={y(195) - 6} textAnchor="end" className="fill-danger-fg font-mono text-[11px]">USL 195 kN</text>
          <line x1={x(7)} x2={x(7)} y1="10" y2="180" className="stroke-ai-fg" strokeDasharray="2 4" />
          <text x={x(7) + 6} y="20" className="fill-ai-fg font-mono text-[11px]">die T-42 · 21:55</text>
          <polyline points={pts.map((v, i) => `${x(i)},${y(v)}`).join(" ")} fill="none" className="stroke-accent-fg" strokeWidth="2" />
          {pts.map((v, i) => (
            <circle key={i} cx={x(i)} cy={y(v)} r="3.5" className={v > 195 ? "fill-danger-solid" : "fill-accent-fg"} />
          ))}
        </svg>
      </div>
      <AiNote text="The rise starts after the die T-42 change at 21:55. Two loads are already above the limit." sources={["MES · ST20 force · 21:55", "change · die T-42"]} />
    </>
  );
}

function AskMain() {
  return (
    <>
      <Header id="Traceability Q&A · Line 3 · read-only" title="Ask the MES in plain words" chip={<StatusChip tone="info">Read-only</StatusChip>} />
      <div className="flex items-center gap-2.5 rounded-[14px] border border-control bg-canvas py-3 pr-3 pl-4">
        <Search aria-hidden size={16} className="shrink-0 text-fg-muted" />
        <span className="min-w-0 flex-1 text-[15px] text-fg-primary">How many BRK-220 parts are above 195 kN?</span>
      </div>
      <AiNote
        text={
          <>
            <span className="font-signal text-[22px] leading-7">529</span> of 1,246 suspect parts on Line 3 are above the 195 kN USL.
          </>
        }
        chip="AI answer · from 2 records"
        sources={["MES · ST20 force", "NCR-MNS-2026-014"]}
      />
    </>
  );
}

function HandoverMain() {
  const rows = [
    { id: "NCR-MNS-2026-014", text: "open · containment on BRK-220", chip: <StatusChip tone="warning">Investigating</StatusChip> },
    { id: "HOLD", text: "14 parts returned, held at Line 3", chip: <StatusChip tone="danger">On hold</StatusChip> },
    { id: "OP29", text: "flagged ST20 press force at 21:55", chip: <StatusChip tone="info">Logged</StatusChip> },
  ];
  return (
    <>
      <Header id="Handover · Line 3 · Night shift" title="What the next shift needs to know" chip={<AiChip>AI draft</AiChip>} />
      <ul className="flex flex-col divide-y divide-subtle rounded-[18px] border border-subtle bg-surface">
        {rows.map((r) => (
          <li key={r.id} className="flex flex-wrap items-center gap-x-3 gap-y-1.5 px-4 py-3.5">
            <span className="font-mono text-[12px] text-fg-muted">{r.id}</span>
            <span className="min-w-0 flex-1 text-[15px] text-fg-primary">{r.text}</span>
            {r.chip}
          </li>
        ))}
      </ul>
      <p className="inline-flex items-center gap-1.5 text-[12px] text-fg-secondary">
        <span aria-hidden className="size-1.5 rounded-full bg-fg-muted" /> Draft · needs engineer approval
      </p>
    </>
  );
}

function Header({ id, title, chip }: { id: string; title: string; chip: React.ReactNode }) {
  return (
    <div className="flex flex-col gap-3 sm:flex-row sm:items-start">
      <div className="flex min-w-0 flex-1 flex-col gap-1.5">
        <p className="font-mono text-[11.5px] leading-4 text-fg-muted">{id}</p>
        <h3 className="font-display text-[19px] leading-[26px] font-semibold tracking-[-0.3px] text-fg-primary lg:text-[24px] lg:leading-8">{title}</h3>
      </div>
      {chip}
    </div>
  );
}

function AiNote({ text, sources, chip = "AI note" }: { text: React.ReactNode; sources: string[]; chip?: string }) {
  return (
    <div className="lp-ai-card flex flex-col gap-3 rounded-[18px] p-5">
      <AiChip>{chip}</AiChip>
      <p className="text-[16px] leading-6 text-fg-primary">{text}</p>
      <div className="flex flex-wrap gap-1.5">
        {sources.map((s) => (
          <Citation key={s}>{s}</Citation>
        ))}
      </div>
    </div>
  );
}

const MAINS = [NcrMain, SpcMain, AskMain, HandoverMain];
const PATHS = ["ncrs / NCR-MNS-2026-014", "spc / ST20-force", "trace / ask", "handover / line-3"];

/** Tabs + console. ARIA tablist: roving tabindex, arrow/Home/End, sliding pill, deep links
 *  (#spc-drift…). Callouts float beside the console at xl and become a list below it. */
export function ProductConsole() {
  const [index, setIndex] = useState(0);
  const tabs = useRef<(HTMLButtonElement | null)[]>([]);
  const [pill, setPill] = useState({ x: 0, w: 0 });

  const measure = useCallback(() => {
    const el = tabs.current[index];
    if (el) setPill({ x: el.offsetLeft, w: el.offsetWidth });
  }, [index]);
  useLayoutEffect(measure, [measure]);
  useEffect(() => {
    window.addEventListener("resize", measure);
    document.fonts?.ready.then(measure);
    return () => window.removeEventListener("resize", measure);
  }, [measure]);

  useEffect(() => {
    const fromHash = () => {
      const i = CONSOLE_TABS.findIndex((t) => `#${t.id}` === window.location.hash);
      if (i >= 0) {
        setIndex(i);
        const el = document.getElementById("products");
        if (el) scrollToTarget(el, false);
      }
    };
    fromHash();
    window.addEventListener("hashchange", fromHash);
    return () => window.removeEventListener("hashchange", fromHash);
  }, []);

  const select = (i: number, focus = false) => {
    setIndex(i);
    tabs.current[i]?.scrollIntoView({ block: "nearest", inline: "nearest" });
    if (focus) tabs.current[i]?.focus();
    window.history.replaceState(null, "", `#${CONSOLE_TABS[i]?.id ?? ""}`);
  };
  const onKey = (e: React.KeyboardEvent) => {
    const last = CONSOLE_TABS.length - 1;
    const next = { ArrowRight: index === last ? 0 : index + 1, ArrowLeft: index === 0 ? last : index - 1, Home: 0, End: last }[e.key];
    if (next === undefined) return;
    e.preventDefault();
    select(next, true);
  };

  const tab = CONSOLE_TABS[index] ?? CONSOLE_TABS[0];
  const Main = MAINS[index] ?? NcrMain;

  return (
    <div className="flex w-full min-w-0 flex-col items-center gap-10 lg:gap-12">
      <div data-lp="rise" className="lp-tabbar lp-tabbar-edge -mx-6 w-[calc(100%+48px)] overflow-x-auto px-6 sm:mx-0 sm:w-auto sm:px-0">
        <div role="tablist" aria-label="Products" onKeyDown={onKey} className="lp-glass relative inline-flex gap-1 rounded-full p-[5px]">
          <span aria-hidden className="lp-tab-pill" style={{ translate: `${pill.x - 5}px 0`, width: pill.w, left: 5 }} />
          {CONSOLE_TABS.map((t, i) => (
            <button
              key={t.id}
              ref={(el) => {
                tabs.current[i] = el;
              }}
              id={`tab-${t.id}`}
              role="tab"
              type="button"
              aria-selected={i === index}
              aria-controls={`panel-${t.id}`}
              tabIndex={i === index ? 0 : -1}
              onClick={() => select(i)}
              className={`relative z-10 inline-flex shrink-0 snap-start items-center gap-2 rounded-full px-[18px] py-2.5 text-[14px] leading-5 font-semibold whitespace-nowrap transition-colors duration-200 ${i === index ? "text-fg-primary" : "text-fg-muted hover:text-fg-secondary"}`}
            >
              {i === index && <span aria-hidden className="size-1.5 rounded-full bg-accent-bg" />}
              {t.label}
            </button>
          ))}
        </div>
      </div>

      <div className="relative w-full">
        <div data-lp="rise" className="lp-console overflow-hidden rounded-[24px]">
          {/* Title bar (desktop and tablet). */}
          <div className="hidden h-11 items-center gap-2 border-b border-subtle px-4 sm:flex">
            {[0, 1, 2].map((i) => (
              <span key={i} aria-hidden className="size-2.5 rounded-full bg-strong" />
            ))}
            <span className="min-w-0 truncate pl-3 font-mono text-[11.5px] leading-4 text-fg-muted">app.ruveqalabs.com / {PATHS[index]}</span>
          </div>
          <div className="grid lg:grid-cols-[216px_minmax(0,1fr)]">
            <nav aria-label="Example app navigation" className="hidden flex-col gap-1 border-r border-subtle p-4 lg:flex">
              <div className="px-2 pt-1 pb-5"><Logo width={100} /></div>
              {NAV.map(({ label, Icon }) => {
                const on = label === ACTIVE_NAV[tab.id];
                return (
                  <span key={label} aria-current={on ? "page" : undefined} className={`flex h-9 items-center gap-2.5 rounded-[10px] border px-2.5 text-[13px] ${on ? "lp-nav-on text-fg-primary" : "border-transparent text-fg-secondary"}`}>
                    <Icon aria-hidden size={16} weight={on ? "duotone" : "regular"} className={on ? "text-accent-fg" : "text-fg-muted"} />
                    {label}
                  </span>
                );
              })}
              <span className="flex-1" />
              <span className="flex items-center gap-2 px-2.5 pt-4 font-mono text-[11px] text-fg-muted">
                <ArrowsClockwise aria-hidden size={13} /> synced 2 min ago
              </span>
            </nav>
            <div key={tab.id} id={`panel-${tab.id}`} role="tabpanel" aria-labelledby={`tab-${tab.id}`} className="lp-panel flex min-w-0 flex-col gap-5 p-4 sm:p-6 lg:p-7">
              <Main />
            </div>
          </div>
        </div>

        {/* Callouts: float on the console at xl (Figma 130:812…), a short list below that. */}
        <ul className="mt-5 grid gap-3 sm:grid-cols-3 xl:mt-0 xl:block">
          {CALLOUTS.map((c, i) => (
            <li key={c.title} data-lp="float" className={`lp-callout flex items-start gap-3 rounded-[16px] px-4 py-3 xl:absolute xl:whitespace-nowrap xl:rounded-full xl:py-2.5 xl:pr-5 xl:pl-4 ${["xl:top-[542px] xl:-left-4 min-[1400px]:-left-20", "xl:top-[513px] xl:left-[905px]", "xl:top-[645px] xl:-right-4 min-[1400px]:-right-10"][i]}`}>
              <span aria-hidden className="mt-1.5 size-2 shrink-0 rounded-full bg-accent-fg" />
              <span className="flex flex-col">
                <span className="text-[14px] leading-5 font-semibold text-fg-primary">{c.title}</span>
                <span className="text-[12.5px] leading-[18px] text-fg-secondary">
                  {c.touch ? (
                    <>
                      <span className="pointer-fine:hidden">{c.touch}</span>
                      <span className="hidden pointer-fine:inline">{c.body}</span>
                    </>
                  ) : (
                    c.body
                  )}
                </span>
              </span>
            </li>
          ))}
        </ul>
      </div>
    </div>
  );
}

