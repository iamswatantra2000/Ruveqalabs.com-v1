import type { SearchRecord } from "@/features/docs/content/search-index";

/** Client-side search over the build-time index (small: a few hundred records). Every query
 *  word must match the start of a word in the title or snippet; title hits rank higher. */

export type Hit = SearchRecord & { score: number; snippetView: string };
export type Group = { label: string; hits: Hit[] };

const MAX_RESULTS = 8;

function words(s: string): string[] {
  return s.toLowerCase().split(/[^a-z0-9]+/).filter(Boolean);
}

function matchesWord(text: string, token: string): boolean {
  return words(text).some((w) => w.startsWith(token));
}

/** Snippet window that starts near the first match ("…a tight start and stop point …"). */
function view(snippet: string, tokens: string[]): string {
  const lower = snippet.toLowerCase();
  const first = Math.min(...tokens.map((t) => lower.search(new RegExp(`\\b${t.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")}`))).filter((i) => i >= 0));
  if (!Number.isFinite(first) || first < 48) return snippet;
  const start = snippet.lastIndexOf(" ", first - 24);
  return `…${snippet.slice(start + 1)}`;
}

export function search(index: SearchRecord[], query: string): Group[] {
  const tokens = words(query);
  if (tokens.length === 0) return [];
  const hits: Hit[] = [];
  index.forEach((r, i) => {
    let score = 0;
    for (const t of tokens) {
      const inTitle = matchesWord(r.title, t);
      const inSnippet = matchesWord(r.snippet, t);
      if (!inTitle && !inSnippet) return;
      score += inTitle ? 3 : 1;
    }
    // Headings and terms are more precise than whole pages; earlier records break ties.
    score += r.kind === "heading" ? 0.5 : r.kind === "term" ? 0.4 : 0;
    hits.push({ ...r, score: score - i / 10000, snippetView: view(r.snippet, tokens) });
  });
  hits.sort((a, b) => b.score - a.score);
  const top = hits.slice(0, MAX_RESULTS);
  const groups: Group[] = [];
  for (const h of top) {
    const g = groups.find((x) => x.label === h.group);
    if (g) g.hits.push(h);
    else groups.push({ label: h.group, hits: [h] });
  }
  return groups;
}

function distance(a: string, b: string): number {
  const dp = Array.from({ length: a.length + 1 }, (_, i) => [i, ...Array<number>(b.length).fill(0)]);
  for (let j = 1; j <= b.length; j++) dp[0]![j] = j;
  for (let i = 1; i <= a.length; i++) {
    for (let j = 1; j <= b.length; j++) {
      dp[i]![j] = Math.min(dp[i - 1]![j]! + 1, dp[i]![j - 1]! + 1, dp[i - 1]![j - 1]! + (a[i - 1] === b[j - 1] ? 0 : 1));
    }
  }
  return dp[a.length]![b.length]!;
}

/** "supsect" → "suspect": replaces each query word that matches nothing with the closest word
 *  in the index (edit distance ≤ 2). Undefined when nothing close exists. */
export function didYouMean(index: SearchRecord[], query: string): string | undefined {
  const vocab = new Set(index.flatMap((r) => words(`${r.title} ${r.snippet}`)).filter((w) => w.length >= 3));
  let changed = false;
  const fixed = words(query).map((t) => {
    if ([...vocab].some((w) => w.startsWith(t))) return t;
    let best: string | undefined;
    let bestD = 3;
    for (const w of vocab) {
      if (Math.abs(w.length - t.length) > 2) continue;
      const d = distance(t, w);
      if (d < bestD) {
        bestD = d;
        best = w;
      }
    }
    if (best) {
      changed = true;
      return best;
    }
    return t;
  });
  if (!changed) return undefined;
  const suggestion = fixed.join(" ");
  return search(index, suggestion).length ? suggestion : undefined;
}
