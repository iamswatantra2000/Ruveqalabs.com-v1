/** What a suspect range holds, for the suggested range and one set by hand. */
import { pieceWord, unitWord } from "./by-hand";
import { Group } from "./flow-ui";
import { dayTime, num } from "./ui";
import type { SuspectRange } from "@/lib/api/types";

export function Numbers({ range, tz }: { range: SuspectRange; tz: string }) {
  const top = range.limits[0];
  const kind = range.unit_kind ?? "serial";
  const lots = new Set(range.units?.map((u) => u.number)).size;
  const out = range.candidate.missing?.length ?? 0;
  const cells: { label: string; value: string; note: string; danger?: boolean }[] = [
    { label: `Suspect ${pieceWord(kind, 2)}`, value: num(range.parts), note: lots ? `${num(lots)} ${unitWord(kind, lots)} · ${range.candidate.label}` : range.candidate.label },
    {
      label: top ? `${top.side === "above" ? "Above" : "Below"} ${num(top.lim)}${top.unit ? ` ${top.unit}` : ""}` : "Outside a limit",
      value: range.limits_set === false ? "–" : num(range.out_of_limit),
      note: top ? `${top.parameter.replace(/_/g, " ")} at ${top.station}` : range.limits_set === false ? "no limits set for this plant" : "no process limit broken",
      danger: range.out_of_limit > 0,
    },
    { label: kind === "lot" ? "Affected lots" : "Affected on this NCR", value: num(range.returned), note: out ? `${num(out)} not in the range` : "all inside the range" },
    { label: "Range starts", value: dayTime(range.candidate.made_from ?? range.candidate.from_ts, tz), note: `to ${dayTime(range.candidate.to_ts, tz)}` },
  ];
  return (
    <section aria-label="The suspect range" className="qi-card qi-kpis pt-rise pt-rise-3">
      {cells.map((c) => (
        <div key={c.label} className="qi-kpi">
          <span className="type-caption text-fg-muted">{c.label}</span>
          <span className={`qi-value tnum ${c.value.length > 9 ? "text-[21px]!" : ""} ${c.danger ? "text-danger-fg" : "text-fg-primary"}`}>{c.value}</span>
          <span className={`type-caption ${c.danger ? "text-danger-fg" : "text-fg-muted"}`}>{c.note}</span>
        </div>
      ))}
    </section>
  );
}

/** What a location name means. Ranges frozen before plant settings only knew these two names. */
const OLD = { CUST: "customer", SCRAP: "scrapped" } as Record<string, "customer" | "scrapped">;
export const placeOf = (range: SuspectRange, loc: string) => (range.places ?? OLD)[loc] ?? "stock";

const PLACE = { customer: "At the customer", scrapped: "Already scrapped in-house", stock: "In stock, sort and hold" };

export function Where({ range }: { range: SuspectRange }) {
  const rows = Object.entries(range.locations).sort((a, b) => b[1] - a[1]);
  return (
    <Group title="Where they are now">
      <ul className="qi-card fl-list">
        {rows.map(([loc, n]) => (
          <li key={loc} className="flex items-center gap-5 px-7 py-4">
            <span className="w-20 shrink-0 truncate font-mono text-[12.5px] text-fg-muted">{loc}</span>
            <span className="min-w-0 flex-1 type-body text-fg-primary">{loc === "unknown" ? "No recorded location" : PLACE[placeOf(range, loc)]}</span>
            <span className="type-body font-semibold text-fg-primary tnum">{num(n)}</span>
          </li>
        ))}
      </ul>
    </Group>
  );
}
