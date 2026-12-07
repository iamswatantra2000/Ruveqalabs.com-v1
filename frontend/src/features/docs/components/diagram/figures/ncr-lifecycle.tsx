import { Canvas, Label, Line } from "./svg";
import type { FigureDef } from "./types";

type Tone = "neutral" | "warning" | "info" | "success";
const DOT: Record<Tone, string> = {
  neutral: "bg-fg-muted",
  warning: "bg-warning-solid",
  info: "bg-info-solid",
  success: "bg-success-solid",
};
const CHIP: Record<Tone, string> = {
  neutral: "border-default bg-surface text-fg-secondary",
  warning: "border-warning-border bg-warning-bg text-warning-fg",
  info: "border-info-border bg-info-bg text-info-fg",
  success: "border-success-border bg-success-bg text-success-fg",
};

function Chip({ tone, children }: { tone: Tone; children: string }) {
  return (
    <span className={`inline-flex h-6 items-center gap-1.5 rounded-full border px-2.5 type-docs-caption ${CHIP[tone]}`}>
      <span aria-hidden className={`size-1.5 rounded-full ${DOT[tone]}`} />
      {children}
    </span>
  );
}

const STATES: [string, number, number, Tone, string][] = [
  ["draft", 30, 92, "neutral", "Draft"],
  ["investigating", 182, 92, "warning", "Investigating"],
  ["contained", 334, 92, "warning", "Contained"],
  ["review", 486, 92, "info", "8D in review"],
  ["actions", 486, 212, "warning", "Actions open"],
  ["verifying", 334, 212, "info", "Verifying"],
  ["closed", 182, 212, "success", "Closed"],
];

function Art() {
  return (
    <Canvas height={320}>
      <Label x={30} y={72} size={11} strong>
        START
      </Label>
      <Line d="M164 118 H178" arrow />
      <Line d="M316 118 H330" arrow />
      <Line d="M468 118 H482" arrow />
      <Line d="M552 146 V208" arrow />
      <Line d="M484 238 H470" arrow />
      <Line d="M332 238 H318" arrow />
      {/* Loop 1: a weak 8D goes back to investigation */}
      <Line d="M552 90 V52 H248 V88" dashed arrow />
      <Label x={267} y={34} size={11}>
        Loop 1 · a weak 8D goes back to investigation
      </Label>
      {/* Loop 2: actions didn't work */}
      <Line d="M400 266 V292 H552 V268" dashed arrow />
      <Label x={410} y={296} size={11}>
        Loop 2 · actions didn&apos;t work
      </Label>
    </Canvas>
  );
}

export const ncrLifecycle: FigureDef = {
  label: "NCR statuses",
  caption: "Figure 1 · An NCR from draft to closed, with the two loops back",
  height: 320,
  parts: Object.fromEntries(
    STATES.map(([id, x, y, tone, word]) => [id, { x, y, w: 132, h: 52, content: <Chip tone={tone}>{word}</Chip> }]),
  ),
  Art,
};
