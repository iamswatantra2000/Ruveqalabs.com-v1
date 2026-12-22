import type { StudioLine, StudioStationRow } from "@/lib/api/types";

export type Found = StudioStationRow & { line: string; plant_code: string };

const SKIP = new Set(["the", "a", "an", "on", "in", "of", "for", "explain", "show", "open", "me", "station", "process", "please", "what", "does", "do", "how"]);

/** Stations whose number, name, line or plant holds the words typed; the closest first. Plain word
 *  matching, no AI: "explain the torque station on line 3" finds ST40 Torque station. */
export function findStations(lines: StudioLine[], typed: string): Found[] {
  const words = typed.toLowerCase().split(/[^\p{L}\p{N}]+/u).filter((w) => w && !SKIP.has(w) && w !== "line" && w !== "plant");
  const all = lines.flatMap((l) => l.stations.map((s) => ({ ...s, line: l.line, plant_code: l.plant_code })));
  if (words.length === 0) return [];
  return all
    .map((s) => {
      const name = `${s.code} ${s.name}`.toLowerCase();
      const place = `${s.line} ${s.plant_code}`.toLowerCase().split(" ");
      return { s, score: words.reduce((n, w) => n + (name.includes(w) ? 3 : place.includes(w) ? 1 : 0), 0), named: words.some((w) => name.includes(w)) };
    })
    .filter((x) => x.named)
    .sort((a, b) => b.score - a.score)
    .map((x) => x.s);
}
