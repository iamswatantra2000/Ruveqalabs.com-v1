"use client";

import { createContext, useCallback, useContext, useMemo, useSyncExternalStore } from "react";

import { CANONICAL_LEARNER } from "./presets";
import { EMPTY_PROGRESS, type LessonStatus, type ProgressData, type QuizResult } from "./types";

/** Docs progress layer (build-plan §9 contract). Client only.
 *
 *  Visitors' progress lives in this browser (localStorage, one JSON key). Every storage call is
 *  wrapped: private browsing or blocked storage never throws, it just reports
 *  `useStorageAvailable() === false` and keeps progress in memory for this tab.
 *
 *  Dev default = the canonical learner (brief.md) when nothing is stored yet, so every screen
 *  opens in the state the Figma frames show. Production starts empty.
 *
 *  `?state=` presets (first-visit, all-done, storage-blocked …) are applied by
 *  `<ProgressPresetProvider>` in the docs layout: reads come from the preset and writes stay in
 *  memory, so reviewing a state never touches what the reader has saved. */

const KEY = "rq-docs-progress-v1";
const IS_DEV = process.env.NODE_ENV !== "production";
const FALLBACK = IS_DEV ? CANONICAL_LEARNER : EMPTY_PROGRESS;

type Snapshot = { data: ProgressData; available: boolean };

const SERVER_SNAPSHOT: Snapshot = { data: FALLBACK, available: true };
let snapshot: Snapshot | null = null;
const listeners = new Set<() => void>();

function load(): Snapshot {
  try {
    const raw = window.localStorage.getItem(KEY);
    if (!raw) return { data: FALLBACK, available: true };
    return { data: { ...EMPTY_PROGRESS, ...(JSON.parse(raw) as Partial<ProgressData>) }, available: true };
  } catch {
    return { data: FALLBACK === CANONICAL_LEARNER ? EMPTY_PROGRESS : FALLBACK, available: false };
  }
}

function getSnapshot(): Snapshot {
  if (!snapshot) snapshot = load();
  return snapshot;
}

function subscribe(listener: () => void): () => void {
  listeners.add(listener);
  const onStorage = (e: StorageEvent) => {
    if (e.key !== KEY) return;
    snapshot = load();
    listener();
  };
  window.addEventListener("storage", onStorage);
  return () => {
    listeners.delete(listener);
    window.removeEventListener("storage", onStorage);
  };
}

/** While a `?state=` preset is shown, writes go here instead of storage. */
let presetSink: ((update: (d: ProgressData) => ProgressData) => void) | null = null;

/** Used by ProgressPresetProvider only. */
export function setPresetSink(sink: typeof presetSink) {
  presetSink = sink;
}

function update(fn: (d: ProgressData) => ProgressData) {
  if (presetSink) {
    presetSink(fn);
    return;
  }
  const current = getSnapshot();
  const data = fn(current.data);
  let available = current.available;
  try {
    window.localStorage.setItem(KEY, JSON.stringify(data));
    available = true;
  } catch {
    available = false;
  }
  snapshot = { data, available };
  listeners.forEach((l) => l());
}

// ---- preset context ----------------------------------------------------------------------

export type PresetValue = { data: ProgressData; blocked: boolean } | null;
export const ProgressPresetContext = createContext<PresetValue>(null);

/** The whole progress object (stored or preset). */
export function useProgress(): ProgressData {
  const preset = useContext(ProgressPresetContext);
  const stored = useSyncExternalStore(subscribe, getSnapshot, () => SERVER_SNAPSHOT);
  return preset?.data ?? stored.data;
}

export function useStorageAvailable(): boolean {
  const preset = useContext(ProgressPresetContext);
  const stored = useSyncExternalStore(subscribe, getSnapshot, () => SERVER_SNAPSHOT);
  return preset ? !preset.blocked : stored.available;
}

// ---- reads -------------------------------------------------------------------------------

export function lessonStatusOf(data: ProgressData, href: string): LessonStatus {
  if (data.complete.includes(href)) return "done";
  if (data.visited.includes(href)) return "in-progress";
  return "not-started";
}

export function useLessonStatus(href: string): LessonStatus {
  return lessonStatusOf(useProgress(), href);
}

export function useQuizResult(quizId: string): QuizResult | undefined {
  return useProgress().quiz[quizId];
}

export function useStepTicks(stepsId: string): { ticks: Set<string>; toggle: (stepTitle: string) => void; clear: () => void } {
  const list = useProgress().steps[stepsId];
  const ticks = useMemo(() => new Set(list ?? []), [list]);
  const toggle = useCallback(
    (title: string) =>
      update((d) => {
        const cur = d.steps[stepsId] ?? [];
        const next = cur.includes(title) ? cur.filter((t) => t !== title) : [...cur, title];
        return { ...d, steps: { ...d.steps, [stepsId]: next } };
      }),
    [stepsId],
  );
  const clear = useCallback(() => update((d) => ({ ...d, steps: { ...d.steps, [stepsId]: [] } })), [stepsId]);
  return { ticks, toggle, clear };
}

export function useRole(): [string | undefined, (role: string) => void] {
  const role = useProgress().role;
  const set = useCallback((r: string) => update((d) => ({ ...d, role: r })), []);
  return [role, set];
}

// ---- writes ------------------------------------------------------------------------------

/** Saves a quiz attempt. The first attempt's score is kept as `score`; `best` keeps the best. */
export function saveQuizResult(quizId: string, r: { score: number; total: number; passedOn?: string }) {
  update((d) => {
    const prev = d.quiz[quizId];
    const passed = r.score / r.total >= 0.8;
    const today = new Date().toISOString().slice(0, 10);
    const next: QuizResult = {
      score: prev?.score ?? r.score,
      total: r.total,
      best: Math.max(prev?.best ?? 0, r.score),
      passedOn: prev?.passedOn ?? r.passedOn ?? (passed ? today : undefined),
    };
    return { ...d, quiz: { ...d.quiz, [quizId]: next } };
  });
}

export function markComplete(href: string) {
  update((d) => (d.complete.includes(href) ? d : { ...d, complete: [...d.complete, href], visited: addOnce(d.visited, href) }));
}

export function markVisited(href: string) {
  update((d) => (d.visited.includes(href) ? d : { ...d, visited: [...d.visited, href] }));
}

/** Furthest scroll depth (0–1); only ever grows. */
export function recordDepth(href: string, depth: number) {
  update((d) => {
    const prev = d.depth[href] ?? 0;
    if (depth <= prev + 0.05) return d;
    return { ...d, depth: { ...d.depth, [href]: Math.min(1, depth) } };
  });
}

/** Records the answer in this browser, then (when `sent`) posts it to /api/docs/feedback.
 *  localStorage stays the record of what this browser sent; `delivered` says whether the server
 *  has it. Network or server failure never throws and never changes what the UI shows.
 *  Under a `?state=` preset nothing is posted (review only). */
export function saveFeedback(href: string, answer: ProgressData["feedback"][string]) {
  const reviewing = presetSink !== null;
  update((d) => ({ ...d, feedback: { ...d.feedback, [href]: answer } }));
  if (!answer.sent || reviewing) return;
  void postFeedback(href, answer).then((delivered) =>
    update((d) => {
      const cur = d.feedback[href];
      // Only mark the answer we posted (the reader may have changed it meanwhile).
      if (!cur || cur.answer !== answer.answer || cur.comment !== answer.comment) return d;
      return { ...d, feedback: { ...d.feedback, [href]: { ...cur, delivered } } };
    }),
  );
}

async function postFeedback(href: string, answer: ProgressData["feedback"][string]): Promise<"server" | "browser"> {
  try {
    const res = await fetch("/api/docs/feedback", {
      method: "POST",
      headers: { "content-type": "application/json" },
      body: JSON.stringify({ path: href, helpful: answer.answer === "yes", comment: answer.comment }),
      keepalive: true,
    });
    return res.ok ? "server" : "browser";
  } catch {
    return "browser";
  }
}

export function rememberSearchHit(href: string) {
  update((d) => ({ ...d, recent: [href, ...d.recent.filter((h) => h !== href)].slice(0, 5) }));
}

export function resetProgress() {
  update(() => EMPTY_PROGRESS);
}

function addOnce(list: string[], item: string): string[] {
  return list.includes(item) ? list : [...list, item];
}
