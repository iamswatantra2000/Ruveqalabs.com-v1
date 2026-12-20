/** The example case (Figma "📚 Docs · Story redesign (Dec 20)"): one complaint in five steps.
 *  Every number comes from the demo plant (database/seeds/demo_brk220/scenario.toml). */
export type CaseStep = {
  slug: string;
  name: string;
  question: string;
  lead: string;
  /** How-to page for this step, once the product guide exists. */
  doIt?: string;
  learn: string;
};

export const CASE_STEPS: readonly CaseStep[] = [
  {
    slug: "complaint",
    name: "Complaint",
    question: "What went wrong?",
    lead: "On 2 December, a customer sent this message. Four small facts in it tell the team where to start.",
    doIt: "/docs/product/raise-an-ncr",
    learn: "/docs/quality/describe-a-problem",
  },
  {
    slug: "block",
    name: "Block",
    question: "Which parts are at risk?",
    lead: "The customer sent back 14 brackets. But the cracks began when the die, the tool that bends them, was changed. Every part made since is at risk.",
    doIt: "/docs/product/block-suspect-parts",
    learn: "/docs/mes/genealogy-and-traceability",
  },
  {
    slug: "find-the-cause",
    name: "Find the cause",
    question: "Why did it happen?",
    lead: "The die change is a clue, not the cause. Keep asking why until you reach something you can fix.",
    learn: "/docs/quality/5-why-and-fishbone",
  },
  {
    slug: "fix",
    name: "Fix",
    question: "How do we stop it?",
    lead: "There were two root causes, so the team makes two fixes. Turn them on and watch the line.",
    learn: "/docs/quality/8d-method",
  },
  {
    slug: "report",
    name: "Report",
    question: "What do we tell the customer?",
    lead: "They want to know one thing: will it happen again? The 8D report answers with facts you already have.",
    learn: "/docs/quality/write-an-8d-report",
  },
];

export const stepHref = (slug: string) => `/docs/case/${slug}`;
