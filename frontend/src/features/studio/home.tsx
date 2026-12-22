"use client";

import { ArrowRight, Check, GitCompare, PencilLine } from "lucide-react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState } from "react";

import { findStations } from "./find";
import { Tag } from "@/features/ncr/flow-ui";
import type { StudioLine } from "@/lib/api/types";

const DOORS = [
  { title: "Explain a process", body: "See each step in plain words, and what looks wrong.", icon: Check, href: "/studio/lines" },
  { title: "Compare two versions", body: "Check that a new version still does the same thing.", icon: GitCompare, href: "/studio/compare" },
  { title: "Change or build", body: "Say it in plain words. Studio drafts it and tests it.", icon: PencilLine },
];

/** Studio's first screen: one question that opens into what Studio can do, drawn like its logo.
 *  The box finds a station by plain words; nothing is sent anywhere. */
export function StudioHome({ lines }: { lines: StudioLine[] }) {
  const router = useRouter();
  const [typed, setTyped] = useState("");
  const found = findStations(lines, typed).slice(0, 3);
  const nothing = typed.trim().length > 1 && found.length === 0;

  return (
    <div className="grid items-center gap-y-12 lg:grid-cols-[minmax(0,1fr)_150px_360px]">
      {/* On a wide screen the box sits at the middle, where the three lines start. */}
      <div className="relative flex flex-col gap-6 lg:block lg:h-[420px]">
        <h1 className="st-display text-fg-primary lg:absolute lg:bottom-[calc(50%+60px)]">
          Which process do you
          <br />
          want to understand?
        </h1>
        <form
          role="search"
          className="lg:absolute lg:inset-x-0 lg:top-1/2 lg:-translate-y-1/2"
          onSubmit={(e) => {
            e.preventDefault();
            router.push(found[0] ? `/studio/stations/${found[0].process_id}` : "/studio/lines");
          }}
        >
          <label className="st-ask">
            <span className="sr-only">Find a station</span>
            <input value={typed} onChange={(e) => setTyped(e.target.value)} placeholder="Type a station, like “torque” or “ST40”" autoComplete="off" autoFocus />
          </label>
        </form>
        <div className="flex min-h-[132px] flex-col gap-1 lg:absolute lg:inset-x-0 lg:top-[calc(50%+44px)]" aria-live="polite">
          {found.map((s, i) => (
            <Link key={s.process_id} href={`/studio/stations/${s.process_id}`} className="group flex min-h-11 items-center gap-3 rounded-full px-7 st-body duration-fast hover:bg-sunken">
              <span className="font-semibold text-fg-primary">{s.name}</span>
              <span className="type-body-sm text-fg-muted">
                {s.code} · Line {s.line}
              </span>
              <span className="ml-auto type-body-sm text-fg-muted">{i === 0 && "Press Enter"}</span>
              <ArrowRight aria-hidden size={16} strokeWidth={2} className="text-accent-fg" />
            </Link>
          ))}
          {nothing && (
            <p className="px-7 py-2 type-body-sm text-fg-secondary">
              No station has that name.{" "}
              <Link href="/studio/lines" className="font-semibold text-accent-fg hover:underline">
                See all stations
              </Link>
            </p>
          )}
          {!typed.trim() && (
            <p className="px-7 py-2 type-body-sm text-fg-muted">
              Not here yet?{" "}
              <Link href="/studio/load" className="font-semibold text-accent-fg hover:underline">
                Load a process file
              </Link>
            </p>
          )}
        </div>
      </div>

      <svg aria-hidden viewBox="0 0 150 420" className="st-fan hidden h-[420px] w-[150px] lg:block">
        <path pathLength={1} d="M14 210H36C104 210 74 70 142 70" strokeWidth={3} />
        <path pathLength={1} d="M14 210H36C104 210 74 350 142 350" strokeWidth={3} />
        <path pathLength={1} d="M14 210H142" strokeWidth={4} />
        <circle cx="14" cy="210" r="11" className="fill-[var(--accent-bg)]" />
      </svg>

      <ul className="flex flex-col gap-5 lg:h-[420px] lg:justify-between lg:gap-0">
        {DOORS.map(({ title, body, icon: Icon, href }) => {
          const inner = (
            <>
              <Icon aria-hidden size={20} strokeWidth={1.75} className={`shrink-0 ${href ? "text-accent-fg" : "text-fg-muted"}`} />
              <span className="flex flex-col gap-0.5">
                <span className={`flex items-center gap-2.5 st-body font-semibold ${href ? "text-fg-primary" : "text-fg-secondary"}`}>
                  {title} {!href && <Tag>Coming next</Tag>}
                </span>
                <span className={`type-body-sm ${href ? "text-fg-secondary" : "text-fg-muted"}`}>{body}</span>
              </span>
            </>
          );
          return (
            <li key={title}>
              {href ? (
                <Link href={href} className="qi-card pt-tile flex! h-[120px] flex-row! items-center gap-4 px-6">
                  {inner}
                </Link>
              ) : (
                <div className="qi-card flex h-[120px] items-center gap-4 px-6">{inner}</div>
              )}
            </li>
          );
        })}
      </ul>
    </div>
  );
}
