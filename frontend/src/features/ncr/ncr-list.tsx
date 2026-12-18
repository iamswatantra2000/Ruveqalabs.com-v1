"use client";

import { ArrowRight, Search, X } from "lucide-react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { useCallback, useEffect, useMemo, useRef, useState } from "react";

import { btn, Calm, FlowHeader, Group, Note } from "./flow-ui";
import { TABS, ago, byUrgency, needsMe, nextAction, tabFilter, urgencyOf, type TabId, type Who } from "./queue";
import { STAGES, StageTrack, stageIndex, stageOf } from "./stage";
import { dayTime, defectName, num } from "./ui";
import { dueDay } from "@/features/eightd/report-parts";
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

/** NCR list (Figma 05, 05b, S2): tabs, rows grouped by who holds the next move, a stage track
 *  per row, a peek panel and the caught-up state. ↑↓ move, Space peeks,
 *  Enter opens. */
export function NcrListView({ ncrs, limit, plants, canRaise, tab: initialTab, q: initialQ, peek: initialPeek, who }: Props) {
  const FILTER = useMemo(() => tabFilter(who), [who]);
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
      [n.number, n.title, n.customer, n.complaint_ref, n.part_no, n.line, n.defect_code, n.defect_name].some((v) => v?.toLowerCase().includes(needle)),
    );
  }, [ncrs, q]);

  const counts = useMemo(() => Object.fromEntries(TABS.map((t) => [t.id, matches.filter(FILTER[t.id]).length])) as Record<TabId, number>, [matches, FILTER]);

  const groups = useMemo(() => {
    const shown = matches.filter(FILTER[tab]).sort(byUrgency);
    if (tab === "closed" || tab === "waiting") return [{ title: null, items: shown }];
    const mine = shown.filter((n) => needsMe(n, who));
    const others = shown.filter((n) => !needsMe(n, who));
    return [
      { title: "Needs you", items: mine },
      { title: tab === "all" ? "Waiting on others and closed" : "Waiting on others", items: others },
    ].filter((g) => g.items.length);
  }, [matches, tab, FILTER, who]);
  const flat = useMemo(() => groups.flatMap((g) => g.items), [groups]);
  const peek = peekId ? (ncrs.find((n) => n.id === peekId) ?? null) : null;

  // Keep the URL shareable (tab, search, peek) without a server round trip.
  useEffect(() => {
    const params = new URLSearchParams();
    if (tab !== "open") params.set("tab", tab);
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

  const open = ncrs.filter((n) => n.status !== "closed").length;
  const mineCount = ncrs.filter((n) => needsMe(n, who)).length;
  const raise = canRaise && (
    <Link href="/ncrs/new" transitionTypes={["nav-forward"]} className={peek ? btn.ghost : btn.primary}>
      Raise an NCR
    </Link>
  );

  if (ncrs.length === 0)
    return (
      <div className="flex flex-col gap-10">
        <FlowHeader crumbs={[{ label: "NCRs" }]} eyebrow={plants.join(" · ")} lead="No NCRs yet." rest={canRaise ? "Raise the first one." : undefined}>
          {raise}
        </FlowHeader>
        <Calm title={canRaise ? "Start from a customer complaint" : "Nothing to show yet"}>
          {canRaise
            ? "You need the serial or lot numbers of the bad parts and a recent export from your MES."
            : "NCRs raised in your plant will show here. Your role can view them, not raise them."}
        </Calm>
      </div>
    );

  return (
    <div className="flex flex-col gap-10">
      <FlowHeader
        crumbs={[{ label: "NCRs" }]}
        eyebrow={plants.join(" · ")}
        lead={open ? `${open} NCR${open === 1 ? " is" : "s are"} open.` : "Nothing is open."}
        rest={mineCount ? `${mineCount} need${mineCount === 1 ? "s" : ""} you.` : "None need you."}
      >
        {raise}
      </FlowHeader>

      <div className="pt-rise pt-rise-2 flex flex-wrap items-center justify-between gap-4">
        <div role="group" aria-label="Filter NCRs" className="flex items-center gap-1 rounded-full bg-sunken p-1">
          {TABS.map((t) => (
            <button
              key={t.id}
              type="button"
              aria-pressed={tab === t.id}
              onClick={() => {
                setTab(t.id);
                setCursor(0);
              }}
              className="flex h-11 items-center gap-1.5 rounded-full border border-transparent px-4 type-body-sm text-fg-secondary duration-fast hover:text-fg-primary aria-pressed:border-default aria-pressed:bg-surface aria-pressed:font-semibold aria-pressed:text-fg-primary"
            >
              {t.label}
              <span className="text-fg-muted tnum">{counts[t.id]}</span>
            </button>
          ))}
        </div>
        <label className="relative w-full max-w-[280px]">
          <Search aria-hidden size={16} strokeWidth={1.75} className="absolute top-1/2 left-4 -translate-y-1/2 text-fg-muted" />
          <input
            type="search"
            value={q}
            onChange={(e) => setQ(e.target.value)}
            placeholder="Find by NCR, part, customer"
            aria-label="Find NCRs"
            className="pt-field rounded-full! pl-10! type-body-sm"
          />
        </label>
      </div>

      <div className="pt-rise pt-rise-3 flex items-start gap-6">
        <div className="flex min-w-0 flex-1 flex-col gap-8" onKeyDown={onKey}>
          {flat.length === 0 ? (
            tab === "me" && !q ? (
              <Calm
                title="You're all caught up"
                action={
                  <button type="button" onClick={() => setTab("waiting")} className={btn.ghostSm}>
                    See what others are working on
                  </button>
                }
              >
                Nothing needs your move right now.
              </Calm>
            ) : (
              <p className="qi-card px-8 py-12 text-center type-body text-fg-secondary">No NCRs match{q ? ` “${q}”` : " this view"}.</p>
            )
          ) : (
            groups.map((g) => {
              const rowsList = (
                <ul className="qi-card">
                  {g.items.map((n) => {
                    const i = flat.indexOf(n);
                    return (
                      <Row
                        key={n.id}
                        ncr={n}
                        index={i}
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
              );
              return g.title ? (
                <Group key={g.title} title={g.title} count={g.items.length}>
                  {rowsList}
                </Group>
              ) : (
                <div key="all">{rowsList}</div>
              );
            })
          )}
          <p className="flex flex-wrap items-center gap-x-4 gap-y-1 type-caption text-fg-muted">
            <span className="max-xl:hidden">
              <kbd className="kbd">↑</kbd> <kbd className="kbd">↓</kbd> move · <kbd className="kbd">Space</kbd> peek · <kbd className="kbd">Enter</kbd> open
            </span>
            {ncrs.length >= limit && <span className="ml-auto">Showing the newest {limit} NCRs</span>}
          </p>
        </div>
        {peek && <Peek who={who} ncr={peek} onClose={() => setPeekId(null)} />}
      </div>
    </div>
  );
}

type RowProps = {
  ncr: Ncr;
  index: number;
  ref: (el: HTMLAnchorElement | null) => void;
  selected: boolean;
  onFocus: () => void;
  onPeek: () => void;
};

function Row({ ncr: n, index, ref, selected, onFocus, onPeek }: RowProps) {
  const stage = stageOf(n.status);
  return (
    <li className="group relative">
      <Link
        ref={ref}
        href={`/ncrs/${n.id}`}
        transitionTypes={["nav-forward"]}
        onFocus={onFocus}
        data-selected={selected ? "" : undefined}
        className="qi-row fl-row"
        style={{ "--i": Math.min(index, 8) } as React.CSSProperties}
      >
        <span aria-hidden className="qi-rail" data-tone={urgencyOf(n)} />
        <span className="flex min-w-0 flex-col gap-1">
          <span className="truncate type-body font-semibold text-fg-primary">{n.title}</span>
          <span className="truncate type-body-sm text-fg-muted">
            <span className="font-mono text-[12.5px]">{n.number}</span> ·{" "}
            <time dateTime={n.created_at} title={dayTime(n.created_at, n.time_zone)}>
              raised {ago(n.created_at)}
            </time>
            {n.late && <span className="font-medium text-danger-fg"> · 8D late</span>}
          </span>
        </span>
        <span className="flex flex-col gap-2 xl:group-hover:invisible">
          <StageTrack stage={stage} />
          <span className="type-caption text-fg-secondary">{stage}</span>
        </span>
        <ArrowRight aria-hidden size={16} strokeWidth={1.75} className="pt-arrow text-fg-muted" />
      </Link>
      <button type="button" onClick={onPeek} tabIndex={-1} aria-label={`Peek ${n.number}`} className={`${btn.ghostSm} absolute! top-1/2 right-16 hidden! -translate-y-1/2 bg-surface! xl:group-hover:flex!`}>
        Peek
      </button>
    </li>
  );
}

/** Peek panel (Figma 05b): enough to decide without leaving the list. */
function Peek({ ncr: n, onClose, who }: { ncr: Ncr; onClose: () => void; who: Who }) {
  const stage = stageOf(n.status);
  const facts: [string, string | null][] = [
    ["Customer", n.customer],
    ["Complaint", n.complaint_ref],
    ["Affected", n.returned ? num(n.returned) : null],
    ["Line", n.line],
    ["8D due", n.due_on && `${dueDay(n.due_on)}${n.late ? ", late" : ""}`],
    ["Defect", defectName(n)],
    ["Stage", stage === "Closed" ? "Closed" : `${stageIndex(stage) + 1} of ${STAGES.length} · ${stage}`],
  ];
  return (
    <aside aria-label={`${n.number} peek`} className="qi-card sticky top-24 flex w-[340px] shrink-0 flex-col gap-6 p-7 max-xl:hidden">
      <div className="flex flex-col gap-2">
        <div className="flex items-center justify-between">
          <span className="font-mono text-[12.5px] text-fg-muted">{n.number}</span>
          <button type="button" onClick={onClose} aria-label="Close peek" className="-my-3 -mr-3 flex size-11 items-center justify-center rounded-full text-fg-muted hover:bg-sunken hover:text-fg-primary">
            <X aria-hidden size={16} strokeWidth={1.75} />
          </button>
        </div>
        <h2 className="pt-h2 text-fg-primary">{n.title}</h2>
      </div>
      {urgencyOf(n) === "danger" && (
        <Note tone="danger" title="Suspect parts are not contained yet">
          Confirm the range and block the stock.
        </Note>
      )}
      <dl className="fl-list">
        {facts
          .filter(([, v]) => v)
          .map(([k, v]) => (
            <div key={k} className="flex justify-between gap-4 py-3 type-body-sm">
              <dt className="text-fg-muted">{k}</dt>
              <dd className="text-right font-medium text-fg-primary">{v}</dd>
            </div>
          ))}
      </dl>
      <Link href={`/ncrs/${n.id}`} transitionTypes={["nav-forward"]} className={btn.primary}>
        {n.status === "closed" ? "Open the NCR" : nextAction(n, who)} <ArrowRight aria-hidden size={16} strokeWidth={2} className="pt-arrow" />
      </Link>
    </aside>
  );
}
