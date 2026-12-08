import type { ImportIssue } from "@/lib/api/types";

const TZ = "Asia/Kolkata"; // plant time; plant settings will carry their own zone later

export const num = (n: number) => n.toLocaleString("en-IN");

const DAY = new Intl.DateTimeFormat("en-IN", { day: "numeric", month: "short", timeZone: TZ });
const DAY_TIME = new Intl.DateTimeFormat("en-IN", {
  day: "numeric",
  month: "short",
  hour: "2-digit",
  minute: "2-digit",
  hour12: false,
  timeZone: TZ,
});

export const day = (iso: string) => DAY.format(new Date(iso));
export const dayTime = (iso: string) => DAY_TIME.format(new Date(iso));

export function fileSize(bytes: number): string {
  return bytes >= 1024 * 1024 ? `${(bytes / 1024 / 1024).toFixed(1)} MB` : `${Math.max(1, Math.round(bytes / 1024))} KB`;
}

/** Screen names for our tables (the Validate and Done screens' wording). */
export const TABLE_LABEL: Record<string, string> = {
  production_events: "Part events",
  process_parameters: "Process results",
  material_consumption: "Genealogy links",
  quality_results: "Inspections",
  equipment_events: "Tool and die changes",
};

/** Issues that share level, sheet, column and problem, shown as one line:
 *  "row 4,118", "rows 4,119–4,138" (a run) or "164 rows, first row 1,336" (scattered). */
export type IssueGroup = {
  key: string;
  level: ImportIssue["level"];
  sheet: string | null;
  column: string | null;
  code: string;
  message: string;
  rows: number[];
  value: ImportIssue["value"];
  sameValue: boolean;
};

export function groupIssues(issues: ImportIssue[]): IssueGroup[] {
  const groups = new Map<string, IssueGroup>();
  for (const i of issues) {
    const key = [i.level, i.sheet, i.column, i.code].join("|");
    const g = groups.get(key);
    if (!g) {
      groups.set(key, {
        key,
        level: i.level,
        sheet: i.sheet,
        column: i.column,
        code: i.code,
        message: i.message,
        rows: i.row ? [i.row] : [],
        value: i.value,
        sameValue: true,
      });
    } else {
      if (i.row) g.rows.push(i.row);
      if (g.value !== i.value) g.sameValue = false;
      if (g.message !== i.message) g.message = i.message.split(".")[0] + "."; // e.g. different row refs
    }
  }
  const order = { error: 0, warning: 1, info: 2 } as const;
  return [...groups.values()].sort((a, b) => order[a.level] - order[b.level] || (a.rows[0] ?? 0) - (b.rows[0] ?? 0));
}

export function where(g: IssueGroup): string {
  const sheet = g.sheet ?? "File";
  const rows = [...g.rows].sort((a, b) => a - b);
  const first = rows[0];
  const last = rows[rows.length - 1];
  if (first === undefined || last === undefined) return sheet;
  if (rows.length === 1) return `${sheet} · row ${num(first)}`;
  const isRun = rows.every((r, i) => i === 0 || r === (rows[i - 1] ?? 0) + 1);
  return isRun ? `${sheet} · rows ${num(first)}–${num(last)}` : `${sheet} · ${num(rows.length)} rows, first row ${num(first)}`;
}

/** "Problem" and "fix" halves of a message: the first sentence is the problem. */
export function splitMessage(message: string, count: number): [string, string] {
  const [head, ...rest] = message.split(/(?<=\.)\s+/);
  const first = head ?? message;
  const problem = count > 1 ? `${first.replace(/\.$/, "")} (${num(count)} rows)` : first.replace(/\.$/, "");
  return [problem, rest.join(" ")];
}

/** The full issue list as CSV, for "Download the list". */
export function issuesCsv(issues: ImportIssue[]): string {
  const esc = (v: unknown) => {
    const s = v === null || v === undefined ? "" : String(v);
    return /[",\n]/.test(s) ? `"${s.replace(/"/g, '""')}"` : s;
  };
  const head = ["level", "sheet", "row", "column", "value", "problem"];
  return [head.join(","), ...issues.map((i) => [i.level, i.sheet, i.row, i.column, i.value, i.message].map(esc).join(","))].join("\n");
}
