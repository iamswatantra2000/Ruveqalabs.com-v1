import { EMPTY_PROGRESS, type ProgressData } from "./types";

/** The canonical learner (design-squad/ruveqalabs-docs/brief.md, bottom): lessons 4 (5/5), 5, 6,
 *  8 (4/4) done; 7 not started; 9 in progress; Continue → 9; quick start 2 of 6; What is
 *  Ruveqalabs done (D11). Dev default when the browser has nothing stored, and the fixture the
 *  Figma frames were drawn from. Never used in production. */
export const CANONICAL_LEARNER: ProgressData = {
  ...EMPTY_PROGRESS,
  visited: [
    "/docs/get-started/what-is-ruveqalabs",
    "/docs/get-started/quick-start",
    "/docs/learn/8d-method",
    "/docs/learn/describe-a-problem",
    "/docs/learn/5-why-and-fishbone",
    "/docs/learn/what-is-an-mes",
    "/docs/learn/genealogy-and-traceability",
  ],
  complete: [
    "/docs/get-started/what-is-ruveqalabs",
    "/docs/learn/8d-method",
    "/docs/learn/describe-a-problem",
    "/docs/learn/5-why-and-fishbone",
    "/docs/learn/what-is-an-mes",
  ],
  depth: { "/docs/learn/genealogy-and-traceability": 0.66 },
  quiz: {
    "what-is-ruveqalabs-check": { score: 2, total: 2, passedOn: "2026-12-01", best: 2 },
    "8d-method-check": { score: 5, total: 5, passedOn: "2026-12-02", best: 5 },
    "describe-a-problem-check": { score: 4, total: 4, passedOn: "2026-12-03", best: 4 },
    "5-why-and-fishbone-check": { score: 4, total: 4, passedOn: "2026-12-04", best: 4 },
    "what-is-an-mes-check": { score: 4, total: 4, passedOn: "2026-12-05", best: 4 },
  },
  steps: { "quick-start": ["Open the NCR", "Read the investigation"] },
};

/** Every written lesson and guide finished (D02 all done, D11 complete). */
export const ALL_DONE: ProgressData = {
  ...CANONICAL_LEARNER,
  complete: [...CANONICAL_LEARNER.visited],
  depth: {},
  quiz: {
    ...CANONICAL_LEARNER.quiz,
    "quick-start-check": { score: 3, total: 3, passedOn: "2026-12-06", best: 3 },
    "linked-is-not-caused-check": { score: 4, total: 4, passedOn: "2026-12-06", best: 4 },
    "genealogy-and-traceability-check": { score: 4, total: 4, passedOn: "2026-12-06", best: 4 },
  },
  visited: [...CANONICAL_LEARNER.visited, "/docs/learn/linked-is-not-caused"],
  steps: {
    "quick-start": [
      "Open the NCR",
      "Read the investigation",
      "Contain the suspect parts",
      "Draft the 8D",
      "Make the draft yours",
      "Submit for approval",
    ],
  },
};
ALL_DONE.complete = [...ALL_DONE.visited];

/** `?state=` names that replace the stored progress for review (dev and fidelity only).
 *  `storage-blocked` behaves as a browser that refuses localStorage. */
export type ProgressPreset = "first-visit" | "no-progress" | "empty" | "visitor" | "all-done" | "complete" | "storage-blocked" | "in-progress";

export function presetData(state: string | null | undefined): { data: ProgressData; blocked: boolean } | undefined {
  switch (state) {
    case "first-visit":
    case "no-progress":
    case "empty":
      return { data: EMPTY_PROGRESS, blocked: false };
    case "storage-blocked":
      return { data: EMPTY_PROGRESS, blocked: true };
    case "all-done":
    case "complete":
      return { data: ALL_DONE, blocked: false };
    case "in-progress":
      return { data: CANONICAL_LEARNER, blocked: false };
    default:
      return undefined;
  }
}
