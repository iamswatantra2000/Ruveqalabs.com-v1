"use client";

/** The five things a plant admin can set, one per screen (Figma page "Plant settings", ADR-015). */
import { X } from "lucide-react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useState, type ReactNode } from "react";

import { SettingsHeader } from "./shell";
import { city, zoneChoices } from "./zones";
import { btn, Problem, Spin } from "@/features/ncr/flow-ui";
import { num } from "@/features/ncr/ui";
import { apiGetClient, apiPut } from "@/lib/api/client";
import { ApiError, type PlaceMeaning, type PlantSettings, type ProcessLimit } from "@/lib/api/types";
import { time } from "@/lib/plant-time";

export type Setting = "time-zone" | "locations" | "defects" | "limits" | "ids";
type Props = { s: PlantSettings; canEdit: boolean };

const LABEL = "flex min-w-0 flex-col gap-2 type-caption text-fg-secondary";
const CARD = "qi-card pt-rise pt-rise-2 flex flex-col gap-3 p-8";
const count = (n: number, one: string) => `${num(n)} ${one}${n === 1 ? "" : "s"}`;

/** One screen: the question, Save on the right, and the fields. Saving goes back to the list. */
function Editor({ s, canEdit, lead, rest, later, body, path, children }: Props & { lead: string; rest?: string; later?: boolean; path: string; body: object | null; children: ReactNode }) {
  const router = useRouter();
  const [busy, setBusy] = useState(false);
  const [problem, setProblem] = useState<string | null>(null);
  const home = `/plant-settings/${s.plant_id}`;

  async function save() {
    if (!body || busy) return;
    setBusy(true);
    setProblem(null);
    try {
      await apiPut(`/plants/${s.plant_id}/settings/${path}`, body);
      router.push(home);
      router.refresh();
    } catch (err) {
      setBusy(false);
      setProblem(err instanceof ApiError ? err.message : "Something went wrong. Try again.");
    }
  }
  return (
    <form
      className="flex flex-col gap-10"
      onSubmit={(e) => {
        e.preventDefault();
        void save();
      }}
    >
      <SettingsHeader plant={s.plant_name} href={home} lead={lead} rest={rest}>
        <Link href={home} transitionTypes={["nav-back"]} className={btn.ghost}>
          {!canEdit ? "Back" : later ? "Later" : "Cancel"}
        </Link>
        {canEdit && (
          <button type="submit" className={btn.primary} disabled={!body || busy}>
            <Spin on={busy} /> {busy ? "Saving…" : "Save"}
          </button>
        )}
      </SettingsHeader>
      <Problem text={problem} />
      <fieldset disabled={!canEdit || busy} className="min-w-0">
        {children}
      </fieldset>
    </form>
  );
}

export function PlantEditor({ setting, ...p }: Props & { setting: Setting }) {
  switch (setting) {
    case "time-zone":
      return <TimeZone {...p} />;
    case "locations":
      return <Locations {...p} />;
    case "defects":
      return <Defects {...p} />;
    case "limits":
      return <Limits {...p} />;
    case "ids":
      return <Ids {...p} />;
  }
}

function TimeZone({ s, canEdit }: Props) {
  const [zone, setZone] = useState(s.time_zone);
  const [zones] = useState(() => zoneChoices(s.time_zone));
  const [now, setNow] = useState(() => new Date());
  useEffect(() => {
    const t = setInterval(() => setNow(new Date()), 10_000);
    return () => clearInterval(t);
  }, []);
  const can = canEdit && !s.time_zone_locked;
  return (
    <Editor
      s={s}
      canEdit={can}
      path="time-zone"
      lead={s.time_zone_locked ? "The time zone is locked." : "Which time zone is the plant in?"}
      rest={s.time_zone_locked ? "This plant has data." : "It locks with the first file."}
      body={zone === s.time_zone ? null : { time_zone: zone }}
    >
      <div className={CARD}>
        <label className={LABEL}>
          City or time zone
          <select value={zone} onChange={(e) => setZone(e.target.value)} className="pt-field type-body">
            {zones.map((z) => (
              <option key={z} value={z}>
                {city(z)} · {z}
              </option>
            ))}
          </select>
        </label>
        <p className="type-body-sm text-fg-secondary tnum">
          {s.time_zone_locked ? "Its times were read in this zone. To change it, undo the imports first." : `It's ${time(now, zone)} there now. Same as the clock on the wall?`}
        </p>
      </div>
    </Editor>
  );
}

const MEANINGS: { id: PlaceMeaning; label: string }[] = [
  { id: "stock", label: "In stock" },
  { id: "customer", label: "At the customer" },
  { id: "scrapped", label: "Scrapped" },
];

function Locations({ s, canEdit }: Props) {
  const fresh = s.locations.filter((x) => !x.meaning);
  const rows = fresh.length ? fresh : s.locations;
  const [picked, setPicked] = useState<Record<string, PlaceMeaning>>({});
  const items = rows.flatMap((x) => (picked[x.name] && picked[x.name] !== x.meaning ? [{ name: x.name, meaning: picked[x.name] }] : []));
  return (
    <Editor s={s} canEdit={canEdit} path="locations" lead="Where are these parts?" rest={fresh.length ? `${count(fresh.length, "new name")} in your data.` : undefined} later={fresh.length > 0} body={items.length ? { items } : null}>
      {rows.length === 0 ? (
        <Empty>The names come from your first file.</Empty>
      ) : (
        <ul className="qi-card fl-list pt-rise pt-rise-2">
          {rows.map((x) => (
            <li key={x.name} className="flex flex-wrap items-center gap-x-6 gap-y-3 px-8 py-5">
              <span className="flex min-w-0 flex-1 flex-col gap-0.5">
                <span className="truncate font-mono type-body-sm font-medium text-fg-primary">{x.name}</span>
                <span className="type-caption text-fg-muted tnum">{count(x.parts, "piece")}</span>
              </span>
              <span role="group" aria-label={`Where ${x.name} is`} className="flex gap-2.5">
                {MEANINGS.map((m) => (
                  <button
                    key={m.id}
                    type="button"
                    aria-pressed={(picked[x.name] ?? x.meaning) === m.id}
                    onClick={() => setPicked((p) => ({ ...p, [x.name]: m.id }))}
                    className="h-11 rounded-full border border-default bg-surface px-5 type-body-sm font-medium text-fg-primary duration-fast hover:border-strong aria-pressed:border-accent-fg aria-pressed:bg-accent-subtle aria-pressed:text-accent-fg"
                  >
                    {m.label}
                  </button>
                ))}
              </span>
            </li>
          ))}
        </ul>
      )}
    </Editor>
  );
}

function Defects({ s, canEdit }: Props) {
  const fresh = s.defects.filter((x) => !x.name);
  const rows = fresh.length ? fresh : s.defects;
  const [names, setNames] = useState<Record<string, string>>({});
  const items = rows.flatMap((x) => {
    const name = names[x.code]?.trim();
    return name && name !== x.name ? [{ code: x.code, name }] : [];
  });
  return (
    <Editor s={s} canEdit={canEdit} path="defects" lead="What do these codes mean?" rest={fresh.length ? `${count(fresh.length, "new code")} in your data.` : undefined} later={fresh.length > 0} body={items.length ? { items } : null}>
      {rows.length === 0 ? (
        <Empty>The codes come from your first file.</Empty>
      ) : (
        <div className={CARD}>
          <div aria-hidden className="grid grid-cols-[232px_minmax(0,1fr)] gap-6 type-caption text-fg-secondary">
            <span>Code in the file</span>
            <span>Name in the 8D</span>
          </div>
          {rows.map((x, i) => {
            const typed = (names[x.code] ?? "").trim().toLowerCase();
            const same = typed && !x.name ? [...s.defects.filter((d) => d.name), ...rows.slice(0, i)].find((d) => d.code !== x.code && (names[d.code] ?? d.name ?? "").trim().toLowerCase() === typed) : undefined;
            return (
              <div key={x.code} className="grid grid-cols-[232px_minmax(0,1fr)] items-center gap-x-6 gap-y-1.5">
                <span className="truncate font-mono type-body-sm font-medium text-fg-primary">{x.code}</span>
                <input aria-label={`Name of ${x.code}`} value={names[x.code] ?? x.name ?? ""} maxLength={120} onChange={(e) => setNames((n) => ({ ...n, [x.code]: e.target.value }))} className="pt-field type-body" />
                {same && <span className="col-start-2 type-caption text-fg-muted">Same defect as {same.code}. They are counted together.</span>}
              </div>
            );
          })}
        </div>
      )}
    </Editor>
  );
}

type Row = { key: string; id?: string; part_no: string; station: string; parameter: string; unit: string; low: string; high: string };
const blank = (): Row => ({ key: crypto.randomUUID(), part_no: "", station: "", parameter: "", unit: "", low: "", high: "" });
const row = (x: ProcessLimit): Row => ({ ...x, key: x.id, parameter: words(x.parameter), unit: x.unit ?? "", low: x.low?.toString() ?? "", high: x.high?.toString() ?? "" });
const words = (p: string) => p.replace(/_/g, " ").replace(/^./, (c) => c.toUpperCase());
const key = (t: string) => t.replace(/[_\s]+/g, " ").trim().toLowerCase(); // same rule as mesdata.limit_key
const FIELDS = ["part_no", "station", "parameter", "unit", "low", "high"] as const;
const empty = (r: Row) => FIELDS.every((f) => !r[f].trim());
/** A limit as typed: "1100", "0.8" or "0,8". Null when blank, undefined when it isn't a number.
 *  "1,100" can be read two ways, so it is asked again rather than guessed. */
function value(t: string): number | null | undefined {
  const v = t.trim();
  if (!v) return null;
  if (!/^[-+]?\d+([.,]\d+)?$/.test(v) || /^[-+]?[1-9]\d{0,2},\d{3}$/.test(v)) return undefined;
  return Number(v.replace(",", "."));
}

function Limits({ s, canEdit }: Props) {
  const [before] = useState(() => s.limits.map(row));
  const [rows, setRows] = useState(() => (before.length ? before : canEdit ? [blank()] : []));
  const put = (k: string, patch: Partial<Row>) => setRows((all) => all.map((r) => (r.key === k ? { ...r, ...patch } : r)));
  const used = rows.filter((r) => !empty(r) || r.id);
  const changed = used.filter((r) => {
    const was = before.find((b) => b.key === r.key);
    return !was || FIELDS.some((f) => was[f] !== r[f]);
  });
  const removed = before.filter((b) => !rows.some((r) => r.key === b.key)).map((b) => b.key);
  const ready = changed.every((r) => {
    const [low, high] = [value(r.low), value(r.high)];
    return r.part_no.trim() && r.station.trim() && r.parameter.trim() && low !== undefined && high !== undefined && (low !== null || high !== null) && !(low !== null && high !== null && low > high);
  });
  const body =
    ready && (changed.length || removed.length)
      ? { removed, items: changed.map((r) => ({ id: r.id ?? null, part_no: r.part_no, station: r.station, parameter: r.parameter, unit: r.unit.trim() || null, low: value(r.low), high: value(r.high) })) }
      : null;
  const grid = "grid grid-cols-[minmax(0,1.35fr)_minmax(0,1fr)_minmax(0,1.35fr)_88px_104px_104px_44px] items-center gap-3";
  return (
    <Editor s={s} canEdit={canEdit} path="limits" lead="What are the limits?" rest="Parts outside them are flagged." body={body}>
      <datalist id="lim-parts">{s.parts.map((p) => <option key={p} value={p} />)}</datalist>
      <datalist id="lim-stations">{[...new Set(s.measured.map((m) => m.station))].map((p) => <option key={p} value={p} />)}</datalist>
      <datalist id="lim-params">{[...new Set(s.measured.map((m) => words(m.parameter)))].map((p) => <option key={p} value={p} />)}</datalist>
      {!rows.length && !canEdit ? (
        <Empty>No limits are set.</Empty>
      ) : (
        <div className={CARD}>
          {rows.length > 0 && (
            <div aria-hidden className={`${grid} type-caption text-fg-secondary`}>
              {["Part", "Station", "Measurement", "Unit", "Lowest", "Highest", ""].map((h) => (
                <span key={h}>{h}</span>
              ))}
            </div>
          )}
          {rows.map((r, i) => {
            const field = (f: (typeof FIELDS)[number], label: string, list?: string) => {
              const bad = (f === "low" || f === "high") && value(r[f]) === undefined;
              return (
                <input
                  aria-label={`${label}, row ${i + 1}`}
                  aria-invalid={bad || undefined}
                  value={r[f]}
                  list={list}
                  maxLength={f === "unit" ? 20 : 120}
                  inputMode={f === "low" || f === "high" ? "decimal" : undefined}
                  placeholder={f === "low" || f === "high" ? "None" : undefined}
                  onChange={(e) => put(r.key, { [f]: e.target.value })}
                  onBlur={f === "parameter" ? () => !r.unit && put(r.key, { unit: s.measured.find((m) => key(m.parameter) === key(r.parameter))?.unit ?? "" }) : undefined}
                  className={`pt-field type-body-sm ${f === "part_no" || f === "station" ? "font-mono" : "tnum"}`}
                />
              );
            };
            const note = unused(s, r);
            return (
              <div key={r.key} className="flex flex-col gap-1.5">
                <div className={grid}>
                  {field("part_no", "Part", "lim-parts")}
                  {field("station", "Station", "lim-stations")}
                  {field("parameter", "Measurement", "lim-params")}
                  {field("unit", "Unit")}
                  {field("low", "Lowest")}
                  {field("high", "Highest")}
                  {canEdit && (
                    <button type="button" aria-label={`Remove row ${i + 1}`} onClick={() => setRows((all) => all.filter((x) => x.key !== r.key))} className="grid size-11 place-items-center rounded-full text-fg-secondary duration-fast hover:bg-sunken hover:text-fg-primary">
                      <X aria-hidden size={18} strokeWidth={1.75} />
                    </button>
                  )}
                </div>
                {note && <p className="type-caption text-warning-fg">{note}</p>}
              </div>
            );
          })}
          {canEdit && (
            <button type="button" className={`${btn.ghostSm} mt-1 self-start`} onClick={() => setRows((all) => [...all, blank()])}>
              Add another limit
            </button>
          )}
        </div>
      )}
    </Editor>
  );
}

/** Why a filled-in limit judges nothing yet. A silent one would look like "no part is outside". */
function unused(s: PlantSettings, r: Row): string | null {
  if (value(r.low) === undefined || value(r.high) === undefined) return "Write the number without a thousands separator.";
  if (!s.measured.length || !r.part_no.trim() || !r.station.trim() || !r.parameter.trim()) return null;
  if (!s.parts.some((p) => key(p) === key(r.part_no))) return `Your data has no part ${r.part_no.trim()} yet.`;
  const hits = s.measured.filter((m) => key(m.station) === key(r.station) && key(m.parameter) === key(r.parameter));
  if (!hits.length) return `Your data has no ${r.parameter.trim().toLowerCase()} at ${r.station.trim()} yet.`;
  if (!hits.some((m) => key(m.unit ?? "") === key(r.unit))) return `Your data has this in ${hits[0]!.unit ?? "no unit"}, so this limit isn't used.`;
  return null;
}

function Ids({ s, canEdit }: Props) {
  const [serial, setSerial] = useState(s.serial_example ?? "");
  const [staff, setStaff] = useState(s.staff_id_example ?? "");
  const [fit, setFit] = useState<{ of: string; fits: number; total: number } | null>(null);
  const example = serial.trim().toUpperCase();
  useEffect(() => {
    if (!example) return;
    let live = true;
    const t = setTimeout(() => {
      apiGetClient<{ fits: number; total: number }>(`/plants/${s.plant_id}/serial-fit?example=${encodeURIComponent(example)}`)
        .then((f) => live && setFit({ of: example, ...f }))
        .catch(() => undefined); // only a hint; saving still checks
    }, 400);
    return () => {
      live = false;
      clearTimeout(t);
    };
  }, [example, s.plant_id]);
  const shown = fit?.of === example && fit.total ? fit : null;
  const same = example === (s.serial_example ?? "") && staff.trim() === (s.staff_id_example ?? "");
  return (
    <Editor s={s} canEdit={canEdit} path="ids" lead="Type one real example of each." rest="We work out the format." body={same ? null : { serial_example: example || null, staff_id_example: staff.trim() || null }}>
      <div className="qi-card pt-rise pt-rise-2 grid items-start gap-6 p-8 sm:grid-cols-2">
        <label className={LABEL}>
          A serial number
          <input value={serial} maxLength={60} spellCheck={false} onChange={(e) => setSerial(e.target.value)} className="pt-field font-mono type-body-sm" />
          <span role="status" className={`min-h-5 tnum ${!shown ? "text-fg-muted" : shown.fits === shown.total ? "text-success-fg" : "text-warning-fg"}`}>
            {shown ? `Fits ${num(shown.fits)} of ${num(shown.total)} in your data` : example ? "" : "Any format is accepted"}
          </span>
        </label>
        <label className={LABEL}>
          A staff ID
          <input value={staff} maxLength={60} spellCheck={false} onChange={(e) => setStaff(e.target.value)} className="pt-field font-mono type-body-sm" />
          <span className="text-fg-muted">Hidden from AI</span>
        </label>
      </div>
    </Editor>
  );
}

function Empty({ children }: { children: ReactNode }) {
  return <p className="qi-card pt-rise pt-rise-2 p-8 type-body text-fg-secondary">{children}</p>;
}
