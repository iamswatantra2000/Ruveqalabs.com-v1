import { count } from "./ui";
import type { AskAnswer } from "@/lib/api/types";
import { day, dayTime, time } from "@/lib/plant-time";

type Group = NonNullable<AskAnswer["group"]>;

/** The answer as a picture, when there is one to draw. The numbers beside it are exact. */
export function Picture({ answer, kind }: { answer: AskAnswer; kind: string }) {
  if (answer.question === "history") return <Journey answer={answer} />;
  if (!answer.group?.rows.length) return null;
  return answer.question === "failures" ? <Bars group={answer.group} /> : <Flow answer={answer} group={answer.group} kind={kind} />;
}

const TONE = { customer: "var(--accent-bg)", scrapped: "var(--danger-solid)", stock: "var(--fg-muted)" };
const BAND = 152;
const GAP = 8;

/** A lot, a tool's parts or a note's parts, flowing to where they are now. */
function Flow({ answer, group, kind }: { answer: AskAnswer; group: Group; kind: string }) {
  // On a dispatch note's own answer, "1 dispatch note" says nothing new.
  const rows = group.rows.map((r) => (answer.question === "dispatch" && r.meaning === "customer" ? { ...r, detail: "" } : r));
  const all = rows.reduce((n, r) => n + r.pieces, 0) || 1;
  // A very small amount is drawn 8 px thick, so it can be seen.
  const thick = rows.map((r) => Math.max(8, (r.pieces / all) * BAND));
  const slots = thick.map((t) => Math.max(t, t >= 56 ? 64 : 40));
  const height = slots.reduce((a, b) => a + b + GAP, -GAP);
  const left = thick.reduce((a, b) => a + b, 0);
  const flows = rows.map((r, i) => ({
    ...r,
    tone: r.meaning ? TONE[r.meaning] : "var(--border-strong)",
    from: Math.max(0, (height - left) / 2) + sum(thick, i),
    to: sum(slots, i) + GAP * i + (slots[i]! - thick[i]!) / 2,
    thick: thick[i]!,
    slot: slots[i]!,
  }));
  const tall = Math.max(height, left);
  const pieces = answer.tables[0]?.title === "Lots" ? "piece" : "part";
  return (
    <section aria-label={group.title} className="chat-card flex items-center p-8">
      <div className="w-[21%] shrink-0 pr-4">
        <p className="pt-eyebrow text-fg-muted">{kind}</p>
        <p className="chat-num mt-1 break-words text-fg-primary">{answer.value}</p>
        <p className="mt-1 type-body-sm text-fg-secondary tnum">{many(answer.pieces, pieces)}</p>
      </div>
      <svg aria-hidden viewBox={`0 0 100 ${tall}`} preserveAspectRatio="none" style={{ height: tall }} className="chat-flow min-w-0 flex-1">
        {flows.map((f) => (
          <path key={f.label} d={`M0 ${f.from} C50 ${f.from} 50 ${f.to} 100 ${f.to} v${f.thick} C50 ${f.to + f.thick} 50 ${f.from + f.thick} 0 ${f.from + f.thick} Z`} fill={f.tone} opacity={f.meaning === "customer" ? 0.2 : 0.45} />
        ))}
        {flows.map((f) => (
          <g key={f.label} fill={f.tone}>
            <rect x="0" y={f.from} width="1.4" height={f.thick} />
            <rect x="98.6" y={f.to} width="1.4" height={f.thick} />
          </g>
        ))}
      </svg>
      <dl className="flex w-[38%] shrink-0 flex-col pl-6" style={{ gap: GAP, height: tall }}>
        {flows.map((f) => (
          <div key={f.label} style={{ minHeight: f.slot }} className={f.slot >= 64 ? "flex flex-col justify-center" : "flex items-center gap-3"}>
            <dd className={`tnum text-fg-primary ${f.slot >= 64 ? "chat-big order-1" : "type-body-sm font-semibold"}`}>{count(f.pieces)}</dd>
            <dt className={`type-body-sm text-fg-secondary ${f.slot >= 64 ? "order-2" : "min-w-0 leading-[18px]"}`}>
              {[f.label, f.detail && lower(f.detail)].filter(Boolean).join(", ")}
            </dt>
          </div>
        ))}
      </dl>
    </section>
  );
}

const sum = (some: number[], n: number) => some.slice(0, n).reduce((a, b) => a + b, 0);
const many = (n: number, one: string) => `${count(n)} ${one}${n === 1 ? "" : "s"}`;
const lower = (s: string) => s.charAt(0).toLowerCase() + s.slice(1);

/** Failed parts by defect. */
function Bars({ group }: { group: Group }) {
  const most = Math.max(...group.rows.map((r) => r.pieces), 1);
  return (
    <section aria-label={group.title} className="chat-card p-8">
      <dl className="flex flex-col gap-5">
        {group.rows.map((r, i) => (
          <div key={`${r.label} ${r.detail}`} className="grid grid-cols-[30%_1fr_72px] items-center gap-4">
            <dt className="type-body-sm font-semibold break-words text-fg-primary">
              {r.label}
              {r.detail && <span className="block font-mono text-[12.5px] font-medium text-fg-muted">{r.detail}</span>}
            </dt>
            <dd aria-hidden className="h-3 overflow-hidden rounded-full bg-sunken">
              <span className="chat-bar block h-full rounded-full bg-danger-solid" style={{ width: `${Math.max(2, (r.pieces / most) * 100)}%`, animationDelay: `${i * 60}ms` }} />
            </dd>
            <dd className="chat-num text-right text-fg-primary tnum">{count(r.pieces)}</dd>
          </div>
        ))}
      </dl>
    </section>
  );
}

/** One part's way through its stations to where it is now. More than five stops read better as
 *  the records table. */
function Journey({ answer }: { answer: AskAnswer }) {
  const made = answer.tables.find((t) => t.title === "How it was made")?.rows ?? [];
  const facts = answer.tables.find((t) => t.title !== "How it was made")?.rows ?? [];
  const end = facts.find((r) => r.cells.what === "Dispatch" || r.cells.what === "Finished");
  const used = facts.filter((r) => r !== end);
  if (!made.length || made.length > 5) return null;
  const stops = [
    ...made.map(({ cells: c, alert }) => {
      // "195.4 kN, limit 195": the value, then what is said about it.
      const [value, ...more] = (c.value ?? "").split(", ");
      return { name: c.station ?? "", value, at: c.at ? time(c.at, answer.time_zone) : "", more: [c.tool && `Tool ${c.tool}`, ...more.map(upper)], alert: alert === "value", last: false };
    }),
    ...(end ? [{ name: end.cells.result ?? "", value: end.cells.number ?? "", at: when(end.cells.at, answer.time_zone), more: [end.cells.what === "Dispatch" && "Dispatch note"], alert: false, last: true }] : []),
  ];
  return (
    <section aria-label="How it was made" className="chat-card flex flex-col gap-6 p-8">
      <ol className="chat-journey" style={{ gridTemplateColumns: `repeat(${stops.length}, minmax(0, 1fr))` }}>
        {stops.map((s, i) => (
          <li key={i} className="chat-stop" data-alert={s.alert || undefined} data-last={s.last || undefined} style={{ animationDelay: `${i * 90}ms` }}>
            <p className="mt-5 type-body-sm font-semibold text-fg-primary">{s.name}</p>
            {s.value && <p className={`chat-num mt-1 break-words ${s.alert ? "text-danger-fg" : "text-fg-primary"}`}>{s.value}</p>}
            <p className="mt-1 type-body-sm text-fg-muted tnum">{s.at}</p>
            {s.more.filter(Boolean).map((m) => (
              <p key={String(m)} className={`mt-1 type-caption ${s.alert && /^Limit/.test(String(m)) ? "text-danger-fg" : "text-fg-secondary"}`}>
                {m}
              </p>
            ))}
          </li>
        ))}
      </ol>
      {used.length > 0 && (
        <ul className="flex flex-wrap gap-x-6 gap-y-2 border-t border-subtle pt-5 type-body-sm text-fg-secondary">
          {used.map((r, i) => (
            <li key={i}>
              {r.cells.what} <span className="font-mono text-[13px] text-fg-primary">{r.cells.number}</span>
              {r.cells.result && <span className={r.alert ? "text-danger-fg" : undefined}> {lower(r.cells.result)}</span>}
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}

const upper = (s: string) => s.charAt(0).toUpperCase() + s.slice(1);
const when = (at: string | null | undefined, tz: string) => (!at ? "" : at.length === 10 ? day(at, "UTC") : dayTime(at, tz));
