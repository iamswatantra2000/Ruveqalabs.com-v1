import type { StudioLink, StudioStep } from "@/lib/api/types";

/** Where each step and arrow of a process picture goes. Pure, so it is the same on the server and
 *  in the browser. The main path runs left to right, as many steps to a row as fit;
 *  a side path (a fail) starts in the row under the step it leaves. */

export const STEP_W = 196;
export const STEP_H = 64;
const GAP_X = 60;
const ROW = 164;
const PAD = 36;
const LANE = 28;
const APART = 24; // arrows into and out of the same step, up and down, side by side

/** Steps to a row for a space this wide: never one (a line of boxes hides the flow), at most four. */
export const columnsFor = (width: number) => Math.min(4, Math.max(2, Math.floor((width - PAD * 2 + GAP_X) / (STEP_W + GAP_X))));

export type Placed = { id: string; row: number; col: number; x: number; y: number };
export type Edge = { key: string; source: string; target: string; path: string; label: string | null; at: [number, number]; main: boolean };
export type Picture = { steps: Placed[]; edges: Edge[]; width: number; height: number };

const RANK: Record<string, number> = { pass: 0, always: 1 };
const rank = (k: StudioLink) => RANK[k.when] ?? 2;

export function picture(steps: StudioStep[], links: StudioLink[], columns = 4): Picture {
  const known = new Set(steps.map((s) => s.id));
  const out = new Map<string, StudioLink[]>();
  for (const k of links) if (known.has(k.source) && known.has(k.target)) out.set(k.source, [...(out.get(k.source) ?? []), k]);
  for (const list of out.values()) list.sort((a, b) => rank(a) - rank(b));

  const seen = new Set<string>();
  const at = new Map<string, Placed>();
  let rows = 0;

  const chain = (first: string) => {
    const path: string[] = [];
    for (let id: string | undefined = first; id; id = out.get(id)?.find((k) => !seen.has(k.target))?.target) {
      seen.add(id);
      path.push(id);
    }
    return path;
  };
  const place = (path: string[], under: number) => {
    for (let i = 0; i < path.length; i += columns) {
      const part = path.slice(i, i + columns);
      const start = path.length > columns ? 0 : Math.min(under, columns - part.length);
      const row = rows++;
      part.forEach((id, j) => at.set(id, { id, row, col: start + j, x: PAD + (start + j) * (STEP_W + GAP_X), y: PAD + row * ROW }));
      for (const id of part) {
        for (const k of out.get(id) ?? []) if (!seen.has(k.target)) place(chain(k.target), at.get(id)!.col);
      }
    }
  };
  for (const s of steps) if (!seen.has(s.id)) place(chain(s.id), 0);

  const taken = new Set([...at.values()].map((p) => `${p.row}/${p.col}`));
  const edges = links
    .filter((k) => at.has(k.source) && at.has(k.target))
    .map((k, i) => {
      const points = route(at.get(k.source)!, at.get(k.target)!, taken);
      return { key: `${k.source}>${k.target}>${k.when}>${i}`, source: k.source, target: k.target, path: draw(points), label: k.when === "always" ? null : k.when, at: middle(points), main: rank(k) < 2 };
    });
  const cols = Math.max(...[...at.values()].map((p) => p.col), 0) + 1;
  return { steps: steps.map((s) => at.get(s.id)!), edges, width: PAD * 2 + cols * STEP_W + (cols - 1) * GAP_X, height: PAD * 2 + (rows - 1) * ROW + STEP_H + LANE };
}

type Point = [number, number];

function route(s: Placed, t: Placed, taken: Set<string>): Point[] {
  const [sx, tx] = [s.x + STEP_W / 2, t.x + STEP_W / 2];
  const [sy, ty] = [s.y + STEP_H / 2, t.y + STEP_H / 2];
  const [sBottom, tBottom] = [s.y + STEP_H, t.y + STEP_H];
  if (s.row === t.row && t.col === s.col + 1) return [[s.x + STEP_W, sy], [t.x, ty]];
  if (t.row === s.row) return [[sx, sBottom], [sx, sBottom + LANE], [tx, tBottom + LANE], [tx, tBottom]]; // back, under the row
  const down = t.row > s.row;
  if (Math.abs(t.row - s.row) === 1 && s.col === t.col) return down ? [[sx, sBottom], [sx, t.y]] : [[sx - APART, s.y], [tx - APART, tBottom]];
  if (t.row === s.row + 1) return [[sx, sBottom], [sx, sBottom + LANE], [tx + APART, sBottom + LANE], [tx + APART, t.y]];
  if (!down) {
    // Up: straight across and up when nothing stands in the way.
    const step = Math.sign(t.col - s.col);
    let free = step !== 0;
    for (let c = s.col + step; free && c !== t.col + step; c += step) free = !taken.has(`${s.row}/${c}`);
    for (let r = t.row + 1; free && r < s.row; r++) free = !taken.has(`${r}/${t.col}`);
    if (free) return [[step < 0 ? s.x : s.x + STEP_W, sy], [tx, sy], [tx, tBottom]];
  }
  // Round the outside: under this row, up or down the gap left of the target, in from its left.
  const gap = t.x - LANE + 4;
  return [[sx, sBottom], [sx, sBottom + LANE], [gap, sBottom + LANE], [gap, ty], [t.x, ty]];
}

/** Straight lines with soft corners. */
function draw(p: Point[]): string {
  let d = `M${p[0]![0]} ${p[0]![1]}`;
  for (let i = 1; i < p.length - 1; i++) {
    const [a, b, c] = [p[i - 1]!, p[i]!, p[i + 1]!];
    const r = Math.min(10, Math.hypot(b[0] - a[0], b[1] - a[1]) / 2, Math.hypot(c[0] - b[0], c[1] - b[1]) / 2);
    const toward = (q: Point): Point => {
      const len = Math.hypot(q[0] - b[0], q[1] - b[1]) || 1;
      return [b[0] + ((q[0] - b[0]) / len) * r, b[1] + ((q[1] - b[1]) / len) * r];
    };
    const [e, f] = [toward(a), toward(c)];
    d += `L${e[0]} ${e[1]}Q${b[0]} ${b[1]} ${f[0]} ${f[1]}`;
  }
  const last = p[p.length - 1]!;
  return `${d}L${last[0]} ${last[1]}`;
}

/** The middle of the longest stretch: where the label sits. */
function middle(p: Point[]): Point {
  let best: Point = p[0]!;
  let longest = -1;
  for (let i = 1; i < p.length; i++) {
    const [a, b] = [p[i - 1]!, p[i]!];
    const len = Math.hypot(b[0] - a[0], b[1] - a[1]);
    if (len > longest) [longest, best] = [len, [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2]];
  }
  return best;
}
