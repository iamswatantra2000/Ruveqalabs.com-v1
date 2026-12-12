"use client";

import { Check, Search } from "lucide-react";
import { useCallback, useEffect, useLayoutEffect, useRef, useState } from "react";

import { TABS } from "./content";
import { scrollToTarget } from "./landing-motion";
import { AiChip, Arrow, Citation, Confidence, ScreenFrame, StatusChip } from "./parts";

/** 8D Copilot: hypothesis + D4 draft. Edit/Accept work (Signal: human decides, AI drafts). */
function EightDScreen() {
  const [accepted, setAccepted] = useState(false);
  return (
    <ScreenFrame
      path="8D · NCR-MNS-2026-014 · Example NCR"
      status={accepted ? <StatusChip tone="success">Engineer approved</StatusChip> : <StatusChip tone="warning">Investigating</StatusChip>}
    >
      <div className="flex flex-col gap-2.5 rounded-card border border-subtle bg-surface px-4 py-3.5">
        <div className="flex flex-col gap-2 sm:flex-row sm:items-center sm:gap-2.5">
          <div className="flex items-baseline gap-2.5">
            <span className="font-mono text-[13px] text-fg-muted">#1</span>
            <span className="lp-display-sm text-fg-primary">Die T-42 change raised press force</span>
          </div>
          <span className="hidden flex-1 sm:block" />
          <Confidence level={3} word="High" />
        </div>
        <div className="flex flex-wrap gap-1.5">
          <Citation>change · die T-42</Citation>
          <Citation>MES · ST20 force · 21:55</Citation>
        </div>
      </div>
      <div className={`flex flex-col gap-2.5 rounded-card px-4 py-3.5 ${accepted ? "border border-subtle bg-surface" : "lp-ai-block"}`}>
        {!accepted && <AiChip>AI draft · D4 statement</AiChip>}
        <p className="text-body text-fg-primary">
          Press force on ST20 rose above the 195 kN USL from 20 Nov 21:55. 529 of 1,246 parts in the range exceed the
          limit.
        </p>
        <div className="flex flex-wrap items-center gap-2">
          {accepted ? (
            <span className="inline-flex items-center gap-1.5 text-caption text-success-fg">
              <Check aria-hidden size={14} /> Accepted by Owner · you (QE)
            </span>
          ) : (
            <span className="inline-flex h-6 items-center gap-1.5 rounded-full border border-default bg-raised px-2.5 text-caption text-fg-secondary">
              <span aria-hidden className="size-1.5 rounded-full bg-fg-muted" /> Draft · needs engineer approval
            </span>
          )}
          <span className="flex-1" />
          {accepted ? (
            <button type="button" onClick={() => setAccepted(false)} className="h-8 rounded-button px-3.5 text-body-sm font-semibold text-fg-secondary hover:text-fg-primary">
              Undo
            </button>
          ) : (
            <>
              <button type="button" className="h-8 rounded-button border border-strong bg-raised px-3.5 text-body-sm font-semibold text-fg-primary">
                Edit
              </button>
              <button type="button" onClick={() => setAccepted(true)} className="h-8 rounded-button bg-accent-bg px-3.5 text-body-sm font-semibold text-fg-on-accent hover:bg-accent-hover">
                Accept
              </button>
            </>
          )}
        </div>
      </div>
    </ScreenFrame>
  );
}

/** SPC Drift: control chart, USL dashed in danger, points rising after the die change. */
function SpcScreen() {
  const pts = [172, 175, 171, 174, 173, 176, 172, 179, 183, 186, 190, 194, 198, 201];
  const x = (i: number) => 24 + i * 47;
  const y = (v: number) => 170 - (v - 160) * 3.4;
  return (
    <ScreenFrame path="SPC · ST20 press force · Line 3" status={<StatusChip tone="warning">Trend · 7 points rising</StatusChip>}>
      <div className="rounded-card border border-subtle bg-surface p-3">
        <svg viewBox="0 0 660 190" className="h-auto w-full" role="img" aria-label="Press force on ST20 rising toward and above the 195 kN upper limit after 21:55">
          <line x1="0" x2="660" y1={y(195)} y2={y(195)} className="stroke-danger-solid" strokeDasharray="6 5" strokeWidth="1.5" />
          <text x="654" y={y(195) - 6} textAnchor="end" className="fill-danger-fg font-mono text-[11px]">USL 195 kN</text>
          <line x1={x(7)} x2={x(7)} y1="10" y2="180" className="stroke-accent-fg" strokeDasharray="2 4" />
          <text x={x(7) + 6} y="20" className="fill-accent-fg font-mono text-[11px]">die T-42 · 21:55</text>
          <polyline points={pts.map((v, i) => `${x(i)},${y(v)}`).join(" ")} fill="none" className="stroke-accent-bg" strokeWidth="2" />
          {pts.map((v, i) => (
            <circle key={i} cx={x(i)} cy={y(v)} r="3.5" className={v > 195 ? "fill-danger-solid" : "fill-accent-bg"} />
          ))}
        </svg>
      </div>
      <div className="lp-ai-block flex flex-col gap-2.5 rounded-card px-4 py-3.5">
        <AiChip>AI note</AiChip>
        <p className="text-body text-fg-primary">The rise starts after the die T-42 change at 21:55. Two points are already above the limit.</p>
        <div className="flex flex-wrap gap-1.5">
          <Citation>MES · ST20 force · 21:55</Citation>
          <Citation>change · die T-42</Citation>
        </div>
      </div>
    </ScreenFrame>
  );
}

function AskScreen() {
  return (
    <ScreenFrame path="Ask the MES · Line 3" status={<StatusChip tone="info">Read-only</StatusChip>}>
      <div className="flex items-center gap-2.5 rounded-[14px] border border-default bg-canvas py-1.5 pr-1.5 pl-4">
        <Search aria-hidden size={16} className="text-fg-muted" />
        <span className="flex-1 text-body text-fg-primary">How many BRK-220 parts are above 195 kN?</span>
      </div>
      <div className="lp-ai-block flex flex-col gap-2.5 rounded-card px-4 py-3.5">
        <AiChip>AI answer · from 2 records</AiChip>
        <p className="text-body text-fg-primary">
          <span className="lp-kpi text-fg-primary">529</span> of 1,246 suspect parts on Line 3 are above the 195 kN USL.
        </p>
        <div className="flex flex-wrap gap-1.5">
          <Citation>MES · ST20 force</Citation>
          <Citation>NCR-MNS-2026-014</Citation>
        </div>
      </div>
    </ScreenFrame>
  );
}

function HandoverScreen() {
  const rows = [
    { id: "NCR-MNS-2026-014", text: "open · containment on BRK-220", chip: <StatusChip tone="warning">Investigating</StatusChip> },
    { id: "HOLD", text: "14 parts returned, held at Line 3", chip: <StatusChip tone="danger">On hold</StatusChip> },
    { id: "OP29", text: "flagged ST20 press force at 21:55", chip: <StatusChip tone="info">Logged</StatusChip> },
  ];
  return (
    <ScreenFrame path="Handover · Line 3 · Night shift" status={<AiChip>AI draft</AiChip>}>
      <ul className="flex flex-col divide-y divide-subtle rounded-card border border-subtle bg-surface">
        {rows.map((r) => (
          <li key={r.id} className="flex flex-wrap items-center gap-x-3 gap-y-1.5 px-4 py-3">
            <span className="font-mono text-[12px] text-fg-muted">{r.id}</span>
            <span className="min-w-0 flex-1 text-body text-fg-primary">{r.text}</span>
            {r.chip}
          </li>
        ))}
      </ul>
      <div className="flex flex-wrap items-center gap-2">
        <span className="inline-flex h-6 items-center gap-1.5 rounded-full border border-default bg-raised px-2.5 text-caption text-fg-secondary">
          <span aria-hidden className="size-1.5 rounded-full bg-fg-muted" /> Draft · needs engineer approval
        </span>
        <span className="flex-1" />
        <Citation>MES · shift log</Citation>
      </div>
    </ScreenFrame>
  );
}

const SCREENS = [EightDScreen, SpcScreen, AskScreen, HandoverScreen];

/** Product tabs (Figma 30:563): ARIA tablist with roving tabindex, arrow/Home/End keys,
 *  a sliding pill (240 ms) and deep links (#spc-drift…). */
export function ProductTabs() {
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
    return () => window.removeEventListener("resize", measure);
  }, [measure]);

  useEffect(() => {
    const fromHash = () => {
      const i = TABS.findIndex((t) => `#${t.id}` === window.location.hash);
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
    window.history.replaceState(null, "", `#${TABS[i]?.id ?? ""}`);
  };

  const onKey = (e: React.KeyboardEvent) => {
    const last = TABS.length - 1;
    const next = { ArrowRight: index === last ? 0 : index + 1, ArrowLeft: index === 0 ? last : index - 1, Home: 0, End: last }[e.key];
    if (next === undefined) return;
    e.preventDefault();
    select(next, true);
  };

  const tab = TABS[index] ?? TABS[0]!;
  const Screen = SCREENS[index] ?? EightDScreen;

  return (
    <div className="flex w-full min-w-0 flex-col items-center gap-10 lg:gap-12">
      <div className="w-full overflow-x-auto lp-tabbar sm:w-auto">
        <div role="tablist" aria-label="Products" onKeyDown={onKey} className="lp-glass-solid relative inline-flex gap-1 rounded-full p-1.5">
          <span aria-hidden className="lp-tab-pill" style={{ translate: `${pill.x - 6}px 0`, width: pill.w, left: 6 }} />
          {TABS.map((t, i) => (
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
              className={`relative z-10 inline-flex h-10 shrink-0 snap-start items-center gap-2 rounded-full px-[18px] text-body font-semibold whitespace-nowrap transition-colors duration-200 ${i === index ? "text-fg-primary" : "text-fg-muted hover:text-fg-secondary"}`}
            >
              {i === index && <span aria-hidden className="size-1.5 rounded-full bg-accent-bg" />}
              {t.label}
            </button>
          ))}
        </div>
      </div>

      <div
        key={tab.id}
        id={`panel-${tab.id}`}
        role="tabpanel"
        aria-labelledby={`tab-${tab.id}`}
        className="lp-panel grid w-full grid-cols-[minmax(0,1fr)] items-center gap-8 lg:grid-cols-[416px_minmax(0,1fr)] lg:gap-16"
      >
        <div className="flex flex-col gap-[18px]">
          <p className="lp-eyebrow text-accent-fg">{tab.eyebrow}</p>
          <h3 className="lp-h3 text-fg-primary">{tab.title}</h3>
          <p className="lp-body text-fg-secondary">{tab.body}</p>
          <ul className="flex flex-col gap-2.5 pt-1.5">
            {tab.points.map((p) => (
              <li key={p} className="flex items-center gap-2.5 text-body text-fg-primary">
                <Check aria-hidden size={14} className="text-accent-fg" />
                {p}
              </li>
            ))}
          </ul>
          <a href="#book" className="lp-btn mt-2 h-auto w-fit gap-1.5 px-0 text-body font-semibold text-accent-fg">
            {tab.link} <Arrow size={14} />
          </a>
        </div>
        <Screen />
      </div>
    </div>
  );
}
