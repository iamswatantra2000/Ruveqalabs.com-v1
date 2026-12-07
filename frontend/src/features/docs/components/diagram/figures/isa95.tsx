import { Canvas, Label, Line } from "./svg";
import type { FigureDef } from "./types";

const BANDS: [string, string, string, string][] = [
  ["l4", "L4", "Business", "ERP"],
  ["l3", "L3", "Manufacturing operations", "MES"],
  ["l2", "L2", "Monitoring and control", "PLC · SCADA"],
  ["l1", "L1", "Sensing and manipulating", "Sensors"],
  ["l0", "L0", "The physical process", ""],
];

function Art() {
  return (
    <Canvas height={344}>
      <Line d="M332 58 V82" arrow />
      <Line d="M348 82 V58" arrow />
      <Label x={38} y={62} size={11}>
        plans and orders ↓   ↑ results and material used
      </Label>
      <Line d="M340 150 V126" arrow />
      <Label x={185} y={130} size={11}>
        ↑ counts, values, alarms
      </Label>
      <Line d="M384 104 H475" dashed arrow />
      <Label x={392} y={86} size={11}>
        reads exports
      </Label>
      <rect x={480} y={84} width={152} height={40} rx={6} className="fill-accent-subtle stroke-accent-bg" strokeWidth={1.5} />
      <Label x={556} y={97} anchor="middle" size={13} strong>
        Ruveqalabs
      </Label>
      <foreignObject x={480} y={132} width={152} height={64}>
        <p className="type-docs-caption text-fg-muted">One way only: it never writes to your MES, PLCs or machines.</p>
      </foreignObject>
    </Canvas>
  );
}

export const isa95: FigureDef = {
  label: "ISA-95 levels",
  caption: "Figure 1 · The ISA-95 levels, and where Ruveqalabs reads from",
  height: 344,
  parts: Object.fromEntries(
    BANDS.map(([id, lv, name, sys], i) => [
      id,
      {
        x: 16,
        y: 16 + i * 68,
        w: 364,
        h: 40,
        content: (
          <span className="flex w-full items-center gap-3 px-3 text-left">
            <span className="type-docs-code">{lv}</span>
            <span className="flex-1 type-docs-small">{name}</span>
            {sys ? <span className="type-docs-code text-fg-muted">{sys}</span> : null}
          </span>
        ),
      },
    ]),
  ),
  Art,
};
