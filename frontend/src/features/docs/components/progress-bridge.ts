"use client";

/** Components read progress through this file only (build-plan §9 contract). Rohan's store has
 *  landed, so this is now a thin re-export; `useFeedback` is derived here because the store
 *  exposes the raw data rather than a per-page feedback hook. */
import { useProgress } from "@/features/docs/progress/store";
import type { FeedbackAnswer } from "@/features/docs/progress/types";

export {
  markComplete,
  saveFeedback,
  saveQuizResult,
  useLessonStatus,
  useQuizResult,
  useRole,
  useStepTicks,
  useStorageAvailable,
} from "@/features/docs/progress/store";

export function useFeedback(href: string): FeedbackAnswer | undefined {
  return useProgress().feedback[href];
}
