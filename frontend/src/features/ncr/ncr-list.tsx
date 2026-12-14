"use client";

import { ArrowRight, CheckCircle2, Inbox, Maximize2, Search, X } from "lucide-react";
import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { useCallback, useEffect, useMemo, useRef, useState } from "react";

import { TABS, ago, byUrgency, metaLine, needsMe, nextAction, tabFilter, urgencyOf, type TabId, type Who } from "./queue";
import { STAGES, StageTrack, stageIndex, stageOf } from "./stage";
import { StatusChip } from "./status-chip";
import { dayTime, defectName, num } from "./ui";
import { ButtonLink } from "@/components/ui/button";
import type { Ncr } from "@/lib/api/types";

type Props = {
  ncrs: Ncr[];
  limit: number;
  plants: string[];
  canRaise: boolean;
  tab: TabId;
  q: string;
  peek: string | null;
  who: Who;
};

/** NCR list v2 (Figma 22:1188): tabs, rows grouped by who holds the next move, a stage track
 *  per row, a peek panel (23:1346) and the caught-up state (23:1702). ↑↓ move, Space peeks,
 *  Enter opens. */
export function NcrListView({ ncrs, limit, plants, canRaise, tab: initialTab, q: initialQ, peek: initialPeek, who }: Props) {
  const FILTER = useMemo(() => tabFilter(who), [who]);
  const router = useRouter();
  const pathname = usePathname();
  const [tab, setTab] = useState<TabId>(initialTab);
  const [q, setQ] = useState(initialQ);
  const [peekId, setPeekId] = useState<string | null>(initialPeek);
  const [cursor, setCursor] = useState(0);
  const rows = useRef<(HTMLAnchorElement | null)[]>([]);

  const matches = useMemo(() => {
    const needle = q.trim().toLowerCase();
    if (!needle) return ncrs;
    return ncrs.filter((n) =>
      [n.number, n.title, n.customer, n.complaint_ref, n.part_no, n.line, n.defect_code].some((v) => v?.toLowerCase().includes(needle)),
    );
  }, [ncrs, q]);

  const counts = useMemo(() => Object.fromEntries(TABS.map((t) => [t.id, matches.filter(FILTER[t.id]).length])) as Record<TabId, number>, [matches, FILTER]);

  const groups = useMemo(() => {
    const shown = matches.filter(FILTER[tab]).sort(byUrgency);
    if (tab === "closed" || tab === "waiting") return [{ title: null, items: shown }];
    const mine = shown.filter((n) => needsMe(n, who));
    const others = shown.filter((n) => !needsMe(n, who));
    return [
      { title: "Needs you", hint: "most urgent first", items: mine },
      { title: tab === "all" ? "Waiting on others and closed" : "Waiting on others", items: others },
    ].filter((g) => g.items.length);
  }, [matches, tab, FILTER, who]);
  const flat = useMemo(() => groups.flatMap((g) => g.items), [groups]);
  const peek = peekId ? (ncrs.find((n) => n.id === peekId) ?? null) : null;

  // Keep the URL shareable (tab, search, peek) without a server round trip.
  useEffect(() => {
    const params = new URLSearchParams();
    if (tab !== "me") params.set("tab", tab);
    if (q.trim()) params.set("q", q.trim());
    if (peekId) params.set("peek", peekId);
    const qs = params.toString();
    window.history.replaceState(null, "", qs ? `${pathname}?${qs}` : pathname);
  }, [tab, q, peekId, pathname]);

  const onKey = useCallback(
    (e: React.KeyboardEvent) => {
      if (!flat.length) return;
      if (e.key === "ArrowDown" || e.key === "ArrowUp") {
        e.preventDefault();
        const next = Math.min(flat.length - 1, Math.max(0, cursor + (e.key === "ArrowDown" ? 1 : -1)));
        setCursor(next);
        rows.current[next]?.focus();
        const id = flat[next]?.id;
        if (peekId && id) setPeekId(id);
      } else if (e.key === " ") {
        e.preventDefault();
        const n = flat[cursor];
        if (n) setPeekId(peekId === n.id ? null : n.id);
      } else if (e.key === "Escape" && peekId) {
        setPeekId(null);
      }
    },
    [flat, cursor, peekId],
  );

  return (
    <div className="flex flex-col gap-7">
      <header className="flex flex-wrap items-end justify-between gap-6">
        <div className="flex flex-col gap-2">
          <p className="type-body-sm text-fg-muted">{plants.join(", ")}</p>
          <h1 className="font-display text-[28px] leading-9 font-semibold tracking-[-0.02em] text-fg-primary">NCRs and 8Ds</h1>
        </div>
        {canRaise && ncrs.length > 0 && <ButtonLink href="/ncrs/new">New NCR</ButtonLink>}
      </header>

      {ncrs.length === 0 ? (
        <Empty canRaise={canRaise} />
      ) : (
        <>
          <div className="flex flex-wrap items-center justify-between gap-4">
            <div role="tablist" aria-label="Filter NCRs" className="flex items-center gap-1 rounded-[10px] bg-sunken/80 p-1">
              {TABS.map((t) => (
                <button
                  key={t.id}
                  type="button"
                  role="tab"
                  aria-selected={tab === t.id}
                  onClick={() => {
                    setTab(t.id);
                    setCursor(0);
                  }}
                  className="flex h-8 items-center gap-2 rounded-[7px] px-3 type-body-sm font-medium text-fg-secondary duration-fast hover:text-fg-primary aria-selected:bg-surface aria-selected:text-fg-primary aria-selected:shadow-[0_1px_2px_var(--border-strong)]"
                >
                  {t.label}
                  <span className="type-caption text-fg-muted tnum">{counts[t.id]}</span>
                </button>
              ))}
            </div>
            <label className="flex h-9 w-full max-w-[280px] items-center gap-2 rounded-[8px] border border-subtle bg-surface/80 px-3 duration-fast focus-within:border-accent-fg hover:border-default">
              <Search aria-hidden size={15} strokeWidth={1.75} className="text-fg-muted" />
              <input
                type="search"
                value={q}
                onChange={(e) => setQ(e.target.value)}
                placeholder="Filter by NCR, part, customer"
                aria-label="Filter NCRs"
                className="min-w-0 flex-1 bg-transparent type-body-sm text-fg-primary outline-none placeholder:text-fg-muted"
                style={{ boxShadow: "none" }}
              />
            </label>
          </div>

          <div className="flex items-start gap-6">
            <div className="flex min-w-0 flex-1 flex-col gap-6" onKeyDown={onKey}>
              {flat.length === 0 ? (
                tab === "me" && !q ? (
                  <CaughtUp canRaise={canRaise} onWaiting={() => setTab("waiting")} />
                ) : (
                  <p className="app-card px-6 py-10 text-center type-body-sm text-fg-secondary">No NCRs match{q ? ` “${q}”` : " this view"}.</p>
                )
              ) : (
                groups.map((g) => (
                  <section key={g.title ?? "all"} className="flex flex-col gap-2.5">
                    {g.title && (
                      <h2 className="flex items-baseline gap-2 px-1 type-label text-fg-muted">
                        {g.title}
                        <span className="tnum">{g.items.length}</span>
                        {"hint" in g && g.hint && <span className="type-caption font-normal tracking-normal normal-case">· {g.hint}</span>}
                      </h2>
                    )}
                    <div className="app-card overflow-hidden">
                      <div
                        aria-hidden
                        className="grid grid-cols-[minmax(0,1fr)_210px_120px] items-center gap-6 border-b border-subtle px-5 py-2 type-caption text-fg-muted max-lg:hidden"
                      >
                        <span>NCR</span>
                        <span>Stage</span>
                        <span className="text-right">Raised</span>
                      </div>
                      <ul className="divide-y divide-subtle">
                        {g.items.map((n) => {
                          const i = flat.indexOf(n);
                          return (
                            <Row who={who}
                              key={n.id}
                              ncr={n}
                              ref={(el) => {
                                rows.current[i] = el;
                              }}
                              selected={peekId === n.id}
                              onFocus={() => setCursor(i)}
                              onPeek={() => setPeekId(peekId === n.id ? null : n.id)}
                            />
                          );
                        })}
                      </ul>
                    </div>
                  </section>
                ))
              )}
              <p className="flex flex-wrap items-center gap-x-4 gap-y-1 px-1 type-caption text-fg-muted">
                <span>
                  <kbd className="kbd">↑</kbd> <kbd className="kbd">↓</kbd> move
                </span>
                <span>
                  <kbd className="kbd">Space</kbd> peek
                </span>
                <span>
                  <kbd className="kbd">Enter</kbd> open
                </span>
                <span className="ml-auto">{ncrs.length >= limit ? `Showing the newest ${limit} NCRs` : `${ncrs.length} NCR${ncrs.length === 1 ? "" : "s"} in all`}</span>
              </p>
            </div>
            {peek && <Peek who={who} ncr={peek} onClose={() => setPeekId(null)} onOpen={() => router.push(`/ncrs/${peek.id}`)} />}
          </div>
        </>
      )}
    </div>
  );
}

type RowProps = {
  ncr: Ncr;
  ref: (el: HTMLAnchorElement | null) => void;
  selected: boolean;
  onFocus: () => void;
  onPeek: () => void;
};

function Row({ ncr: n, ref, selected, onFocus, onPeek, who }: RowProps & { who: Who }) {
  const urgency = urgencyOf(n);
  const stage = stageOf(n.status);
  return (
    <li className={`group relative duration-fast ${selected ? "bg-accent-subtle" : "hover:bg-sunken/70"}`}>
      {urgency !== "none" && (
        <span aria-hidden className={`absolute top-1/2 left-0 h-8 w-[3px] -translate-y-1/2 rounded-r ${urgency === "danger" ? "bg-danger-solid" : "bg-warning-solid"}`} />
      )}
      <Link
        ref={ref}
        href={`/ncrs/${n.id}`}
        onFocus={onFocus}
        className="grid grid-cols-[minmax(0,1fr)_210px_120px] items-center gap-6 px-5 py-3.5 outline-none max-lg:grid-cols-1 max-lg:gap-2"
      >
        <span className="flex min-w-0 flex-col gap-1">
          <span className="truncate type-body font-medium text-fg-primary">{n.title}</span>
          <span className="truncate font-mono text-[11px] leading-4 text-fg-muted">
            {n.number}
            {metaLine(n) && ` · ${metaLine(n)}`}
          </span>
        </span>
        <span className="flex flex-col gap-1.5">
          <StageTrack stage={stage} />
          <span className={`type-caption ${urgency === "danger" ? "text-danger-fg" : "text-fg-secondary"}`}>
            {stage === "Closed" ? "Closed" : `${stage} · ${nextAction(n, who).toLowerCase()}`}
          </span>
        </span>
        <span className="text-right type-body-sm text-fg-muted tnum max-lg:text-left">
          <time dateTime={n.created_at} title={dayTime(n.created_at)}>
            {ago(n.created_at)}
          </time>
        </span>
      </Link>
      <button
        type="button"
        onClick={onPeek}
        tabIndex={-1}
        aria-label={`Peek ${n.number}`}
        className="absolute top-1/2 right-3 hidden -translate-y-1/2 items-center rounded-[6px] border border-default bg-surface px-2 py-1 type-caption text-fg-secondary group-hover:flex hover:text-fg-primary"
      >
        Peek
      </button>
    </li>
  );
}

/** Peek panel (Figma 23:1346), 420 wide: enough to decide without leaving the list. */
function Peek({ ncr: n, onClose, onOpen, who }: { ncr: Ncr; onClose: () => void; onOpen: () => void; who: Who }) {
  const at = stageIndex(stageOf(n.status));
  const urgency = urgencyOf(n);
  return (
    <aside
      aria-label={`${n.number} peek`}
      className="app-card sticky top-[calc(var(--app-topbar-h)+24px)] flex w-[420px] shrink-0 flex-col gap-5 p-6 shadow-overlay max-xl:hidden"
    >
      <div className="flex items-center gap-2">
        <span className="font-mono type-id text-fg-secondary">{n.number}</span>
        <StatusChip status={n.status} />
        <span className="ml-auto flex items-center gap-1">
          <kbd className="kbd">Esc</kbd>
          <button type="button" onClick={onOpen} aria-label="Open NCR" className="flex size-7 items-center justify-center rounded-[6px] text-fg-muted hover:bg-sunken hover:text-fg-primary">
            <Maximize2 aria-hidden size={14} strokeWidth={1.75} />
          </button>
          <button type="button" onClick={onClose} aria-label="Close peek" className="flex size-7 items-center justify-center rounded-[6px] text-fg-muted hover:bg-sunken hover:text-fg-primary">
            <X aria-hidden size={15} strokeWidth={1.75} />
          </button>
        </span>
      </div>
      <h2 className="font-display text-[20px] leading-7 font-semibold tracking-[-0.01em] text-fg-primary">{n.title}</h2>

      {urgency === "danger" && (
        <div className="flex flex-col gap-0.5 rounded-[10px] border border-danger-border bg-danger-bg px-4 py-3">
          <p className="type-body-sm font-semibold text-danger-fg">Suspect parts not contained yet</p>
          <p className="type-caption text-danger-fg">Confirm the suspect range and block stock.</p>
        </div>
      )}

      <ol aria-label="Stages" className="flex flex-col">
        {STAGES.map((s, i) => {
          const done = i < at;
          const current = i === at;
          return (
            <li key={s} className="relative flex items-center gap-3 pb-3 last:pb-0">
              {i < STAGES.length - 1 && <span aria-hidden className={`absolute top-5 left-[9px] h-[calc(100%-12px)] w-px ${done ? "bg-success-solid" : "bg-default"}`} />}
              <span
                className={`relative flex size-[19px] shrink-0 items-center justify-center rounded-full border text-[10px] font-semibold ${
                  done ? "border-success-solid bg-success-solid text-fg-on-accent" : current ? "border-accent-bg bg-accent-bg text-fg-on-accent" : "border-default bg-surface text-fg-muted"
                }`}
              >
                {done ? <CheckCircle2 aria-hidden size={12} strokeWidth={2.5} /> : i + 1}
              </span>
              <span className={`type-body-sm ${current ? "font-semibold text-fg-primary" : done ? "text-fg-secondary" : "text-fg-muted"}`}>
                {s}
                {current && <span className="font-normal text-fg-muted"> · {nextAction(n, who).toLowerCase()}</span>}
              </span>
            </li>
          );
        })}
      </ol>

      <dl className="grid grid-cols-3 gap-px overflow-hidden rounded-[10px] border border-subtle bg-subtle">
        {[
          { label: "Affected", value: num(n.returned) },
          { label: "Line", value: n.line ?? "—" },
          { label: "Defect", value: n.defect_code ? (defectName(n.defect_code) ?? n.defect_code) : "—" },
        ].map((f) => (
          <div key={f.label} className="flex flex-col gap-0.5 bg-surface px-3 py-2.5">
            <dt className="type-caption text-fg-muted">{f.label}</dt>
            <dd className="truncate type-body font-semibold text-fg-primary tnum">{f.value}</dd>
          </div>
        ))}
      </dl>

      <dl className="flex flex-col gap-1.5 type-body-sm">
        {[
          ["Customer", n.customer],
          ["Complaint", n.complaint_ref],
          ["Part", n.part_no],
          ["Raised", dayTime(n.created_at)],
          ["Contained", n.contained_at ? dayTime(n.contained_at) : null],
        ]
          .filter(([, v]) => v)
          .map(([k, v]) => (
            <div key={k} className="flex justify-between gap-4">
              <dt className="text-fg-muted">{k}</dt>
              <dd className="text-right text-fg-primary">{v}</dd>
            </div>
          ))}
      </dl>

      <div className="flex items-center gap-2 border-t border-subtle pt-4">
        <ButtonLink href={`/ncrs/${n.id}`} icon={<ArrowRight aria-hidden size={16} strokeWidth={2} />} className="flex-1">
          {n.status === "closed" ? "Open NCR" : `Continue · ${nextAction(n, who).toLowerCase()}`}
        </ButtonLink>
      </div>
    </aside>
  );
}

function CaughtUp({ canRaise, onWaiting }: { canRaise: boolean; onWaiting: () => void }) {
  return (
    <section className="app-card flex flex-col items-center gap-3 px-8 py-16 text-center">
      <span className="flex size-11 items-center justify-center rounded-full bg-success-bg text-success-fg">
        <CheckCircle2 aria-hidden size={22} strokeWidth={1.75} />
      </span>
      <h2 className="type-title-2 text-fg-primary">You are all caught up</h2>
      <p className="max-w-sm type-body-sm text-fg-secondary">Nothing needs your move. NCRs with an approver or another team are under “Waiting on others”.</p>
      <div className="mt-2 flex gap-2">
        <button type="button" onClick={onWaiting} className="btn btn-secondary">
          See waiting on others
        </button>
        {canRaise && (
          <ButtonLink variant="ghost" href="/ncrs/new">
            New NCR
          </ButtonLink>
        )}
      </div>
    </section>
  );
}

function Empty({ canRaise }: { canRaise: boolean }) {
  return (
    <section className="app-card flex flex-col items-center gap-3 px-8 py-16 text-center">
      <span className="flex size-11 items-center justify-center rounded-full bg-sunken text-fg-secondary">
        <Inbox aria-hidden size={20} strokeWidth={1.75} />
      </span>
      <h2 className="type-title-2 text-fg-primary">No NCRs yet</h2>
      <p className="max-w-md type-body-sm text-fg-secondary">
        {canRaise
          ? "Raise the first one from a customer complaint or an internal finding."
          : "NCRs raised in your plant will show here. Your role can view them, not raise them."}
      </p>
      <div className="mt-2 flex items-center gap-2">
        {canRaise && <ButtonLink href="/ncrs/new">New NCR</ButtonLink>}
        <ButtonLink variant="ghost" href="/imports">
          Import data
        </ButtonLink>
      </div>
    </section>
  );
}
