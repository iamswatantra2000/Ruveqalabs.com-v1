import { ControlChartRules } from "./control-chart-rules";
import { Cpk } from "./cpk";
import { FiveWhy } from "./five-why";
import { Oee } from "./oee";
import { ProblemStatement } from "./problem-statement";
import { SuspectRange } from "./suspect-range";

/** <Playground name> (Diagrams & Playgrounds 62:2). Server switch; each playground is a client
 *  leaf that server-renders its sample state, so the page reads fine without JS. */
const PLAYGROUNDS = {
  "suspect-range": SuspectRange,
  "problem-statement": ProblemStatement,
  "five-why": FiveWhy,
  oee: Oee,
  cpk: Cpk,
  "control-chart-rules": ControlChartRules,
} as const;

export function Playground({ name }: { name?: string }) {
  const Component = name && name in PLAYGROUNDS ? PLAYGROUNDS[name as keyof typeof PLAYGROUNDS] : undefined;
  if (!Component) {
    return (
      <p className="max-w-docs-prose rounded-card border border-dashed border-strong bg-sunken px-5 py-4 type-docs-small text-fg-muted">
        Playground “{name ?? "unnamed"}” isn&apos;t built yet.
      </p>
    );
  }
  return <Component />;
}
