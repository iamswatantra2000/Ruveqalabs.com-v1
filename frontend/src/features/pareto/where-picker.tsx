"use client";

import { ChevronDown } from "lucide-react";
import { useRouter } from "next/navigation";
import { startTransition } from "react";

import type { ParetoWhere } from "@/lib/api/types";

/** "All stations" and the plant's lines, stations and part numbers, one at a time. */
export function WherePicker({ where, weeks, choices }: { where: ParetoWhere; weeks: number | null; choices: { lines: string[]; stations: string[]; part_nos: string[] } }) {
  const router = useRouter();
  const value = where ? `${where[0]}:${where[1]}` : "";
  const groups: [string, "line" | "station" | "part_no", string[]][] = [
    ["Lines", "line", choices.lines],
    ["Stations", "station", choices.stations],
    ["Part numbers", "part_no", choices.part_nos],
  ];
  return (
    <label className="relative flex items-center">
      <span className="sr-only">Where</span>
      <select
        value={value}
        onChange={(e) => {
          const q = new URLSearchParams();
          if (weeks) q.set("weeks", String(weeks));
          const v = e.target.value;
          if (v) {
            const i = v.indexOf(":");
            q.set(v.slice(0, i), v.slice(i + 1));
          }
          const s = q.toString();
          startTransition(() => router.push(`/quality/pareto${s ? `?${s}` : ""}`));
        }}
        className="h-12 appearance-none rounded-[10px] border border-default bg-surface pl-4 pr-10 type-body-sm text-fg-primary duration-fast hover:border-strong"
      >
        <option value="">All stations</option>
        {groups.map(([label, dim, items]) =>
          items.length ? (
            <optgroup key={dim} label={label}>
              {items.map((v) => (
                <option key={v} value={`${dim}:${v}`}>
                  {dim === "line" ? `Line ${v}` : v}
                </option>
              ))}
            </optgroup>
          ) : null,
        )}
      </select>
      <ChevronDown aria-hidden size={16} className="pointer-events-none absolute right-3.5 text-fg-muted" />
    </label>
  );
}
