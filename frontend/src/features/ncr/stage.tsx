import type { Ncr, NcrStatus } from "@/lib/api/types";

/** The five 8D stages a person sees (Figma Stage track 21:1206). */
export const STAGES = ["Contain", "Find cause", "Write 8D", "Approve", "Act and close"] as const;
export type Stage = (typeof STAGES)[number] | "Closed";

/** Stage from today's statuses. Write 8D has no status yet; it joins with the 8D slice. */
export function stageOf(status: NcrStatus): Stage {
  switch (status) {
    case "contained":
      return "Find cause";
    case "in_review":
      return "Approve";
    case "approved":
      return "Act and close";
    case "closed":
      return "Closed";
    default:
      return "Contain"; // draft, investigating
  }
}

export function stageIndex(stage: Stage): number {
  return stage === "Closed" ? STAGES.length : STAGES.indexOf(stage);
}

/** Who holds the next move. In review sits with the approver; everything else is the QE's. */
export function waitingOnOthers(n: Pick<Ncr, "status">): boolean {
  return n.status === "in_review";
}
export function isOpen(n: Pick<Ncr, "status">): boolean {
  return n.status !== "closed";
}

/** Five 18×4 segments: done = success, current = accent, to do = strong border. */
export function StageTrack({ stage, className = "" }: { stage: Stage; className?: string }) {
  const at = stageIndex(stage);
  return (
    <span
      role="img"
      aria-label={stage === "Closed" ? "All stages done" : `Stage ${at + 1} of ${STAGES.length}: ${stage}`}
      className={`inline-flex items-center gap-[3px] ${className}`}
    >
      {STAGES.map((s, i) => (
        <span
          key={s}
          className={`h-1 w-[18px] rounded-[2px] ${i < at ? "bg-success-solid" : i === at ? "bg-accent-bg" : "bg-strong"}`}
        />
      ))}
    </span>
  );
}
