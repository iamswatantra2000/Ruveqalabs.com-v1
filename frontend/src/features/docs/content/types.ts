/** Frontmatter, as documented in content/docs/README.md. */
export type DocType = "tutorial" | "how-to" | "reference" | "explanation" | "release-note";
export type DocStatus = "draft" | "review" | "published";

export type Frontmatter = {
  title: string;
  description: string;
  type: DocType;
  audience: string[];
  section: string;
  /** Group inside the section (content/sections.ts). */
  group: string;
  order: number;
  time?: string;
  updated?: string;
  status: DocStatus;
  /** "short": the answer, one picture, short steps, then folded help (Figma "Docs · Story redesign", DS3). */
  layout?: "short";
  /** Short guides: the step of the example case that shows this task (features/docs/case/steps.ts). */
  case?: string;
};

/** One .mdx file, without its compiled body (cheap: used for nav, lists and search). */
export type DocMeta = Frontmatter & {
  slug: string;
  /** /docs/<section>/<slug> */
  href: string;
};

export type Heading = { depth: 2 | 3; text: string; id: string };

export type CalloutType = "note" | "tip" | "warning" | "ai" | "todo";
