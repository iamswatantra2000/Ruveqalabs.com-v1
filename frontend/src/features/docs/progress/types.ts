/** Learner progress, kept in this browser (localStorage) until account sync exists.
 *  One typed shape for the whole docs tab; `store.ts` is the only reader/writer. */
export type LessonStatus = "done" | "in-progress" | "not-started";

export type QuizResult = {
  /** First-try score (flows.md open question 2: first try counts). */
  score: number;
  total: number;
  /** ISO date of the first pass (≥ 80 %), shown as "You passed on 2 Dec". */
  passedOn?: string;
  /** Best score across attempts, for Academy "Best 4 of 4". */
  best?: number;
};

export type FeedbackAnswer = {
  answer: "yes" | "no";
  comment?: string;
  sent?: boolean;
  /** Where a sent answer ended up: "server" = saved by /api/docs/feedback; "browser" = the
   *  server wasn't configured or reachable, so only this browser has it. Unset while in flight. */
  delivered?: "server" | "browser";
};

export type ProgressData = {
  /** Page hrefs opened at least once. */
  visited: string[];
  /** Page hrefs marked complete (Next card, Mark as done, quiz end). */
  complete: string[];
  /** Furthest scroll depth per page, 0–1 (drives the in-progress bar on D02). */
  depth: Record<string, number>;
  quiz: Record<string, QuizResult>;
  /** Ticked step titles per Steps id. */
  steps: Record<string, string[]>;
  role?: string;
  feedback: Record<string, FeedbackAnswer>;
  /** Hrefs opened from search, newest first (D09 "Recent"). */
  recent: string[];
};

export const EMPTY_PROGRESS: ProgressData = {
  visited: [],
  complete: [],
  depth: {},
  quiz: {},
  steps: {},
  feedback: {},
  recent: [],
};
