import Link from "next/link";

import { Group } from "./flow-ui";
import { dueDay } from "@/features/eightd/report-parts";
import type { LateItem } from "@/lib/api/types";

const SHOWN = 3;

/** Every late 8D and action in the person's plants, most days late first. */
export function LateItems({ items }: { items: LateItem[] }) {
  if (!items.length) return null;
  const more = items.slice(SHOWN);
  return (
    <Group title="Late" count={items.length}>
      <div className="qi-card">
        <ul className="fl-list">{items.slice(0, SHOWN).map(row)}</ul>
        {more.length > 0 && (
          <details className="border-t border-default">
            <summary className="flex min-h-12 cursor-pointer items-center px-7 type-body-sm font-medium text-accent-fg hover:underline">Show {more.length} more</summary>
            <ul className="fl-list border-t border-default">{more.map(row)}</ul>
          </details>
        )}
      </div>
    </Group>
  );
}

const row = (x: LateItem) => (
  <li key={x.action_id ?? x.ncr_id}>
    <Link href={`/ncrs/${x.ncr_id}`} transitionTypes={["nav-forward"]} className="flex items-center justify-between gap-6 px-7 py-4 duration-fast hover:bg-sunken">
      <span className="flex min-w-0 flex-col gap-1">
        <span className="truncate type-body font-semibold text-fg-primary">{x.action_id ? x.title : `8D: ${x.title}`}</span>
        <span className="truncate type-body-sm text-fg-muted">
          {x.owner && `${x.owner} · `}
          <span className="font-mono text-[12.5px]">{x.number}</span> · due {dueDay(x.due_on)}
        </span>
      </span>
      <span className="shrink-0 type-body-sm font-medium text-danger-fg tnum">
        {x.days_late} day{x.days_late === 1 ? "" : "s"} late
      </span>
    </Link>
  </li>
);
