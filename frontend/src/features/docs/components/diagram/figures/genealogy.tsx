import { Factory, Package, Truck } from "lucide-react";

import { Canvas, Label, Line } from "./svg";
import type { FigureDef } from "./types";

const LOTS: [string, string, number][] = [
  ["ML-8815", "STEEL LOT", 56],
  ["ML-8822", "STEEL LOT", 136],
  ["CL-3104", "COMP. LOT", 216],
];
const SERIALS: [string, number][] = [
  ["BR8001", 40],
  ["BR8002", 92],
  ["BR8003", 144],
  ["BR8004", 196],
  ["BR8005", 248],
];
const PLACES: [string, string, number, typeof Factory][] = [
  ["plant", "Plant · Line 3", 56, Factory],
  ["warehouse", "Warehouse", 136, Package],
  ["customer", "Customer", 216, Truck],
];
const LOT_TO_SERIAL: [string, string][] = [
  ["ML-8815", "BR8001"],
  ["ML-8815", "BR8002"],
  ["ML-8815", "BR8003"],
  ["ML-8822", "BR8004"],
  ["ML-8822", "BR8005"],
  ...SERIALS.map(([s]) => ["CL-3104", s] as [string, string]),
];
const SERIAL_TO_PLACE: [string, string][] = [
  ["BR8001", "customer"],
  ["BR8002", "customer"],
  ["BR8003", "warehouse"],
  ["BR8004", "warehouse"],
  ["BR8005", "plant"],
];

const PATH = {
  backward: {
    nodes: new Set(["BR8001", "ML-8815", "CL-3104"]),
    edges: new Set(["ML-8815>BR8001", "CL-3104>BR8001"]),
    result: "BR8001  ·  ST20 press 22:14  ·  force 41.8 kN  ·  ST30 crack check: pass",
  },
  forward: {
    nodes: new Set(["ML-8815", "BR8001", "BR8002", "BR8003", "warehouse", "customer"]),
    edges: new Set(["ML-8815>BR8001", "ML-8815>BR8002", "ML-8815>BR8003", "BR8001>customer", "BR8002>customer", "BR8003>warehouse"]),
    result: "ML-8815  →  3 serials  →  Customer 2  ·  Warehouse 1  ·  Plant 0",
  },
} as const;

const lotY = (id: string) => (LOTS.find(([l]) => l === id)?.[2] ?? 0) + 24;
const serialY = (id: string) => (SERIALS.find(([s]) => s === id)?.[1] ?? 0) + 16;
const placeY = (id: string) => (PLACES.find(([p]) => p === id)?.[2] ?? 0) + 24;

function NodeBox({ x, y, w, h, on }: { x: number; y: number; w: number; h: number; on: boolean }) {
  return (
    <rect
      x={x}
      y={y}
      width={w}
      height={h}
      rx={6}
      strokeWidth={on ? 2 : 1}
      className={`transition-colors duration-base ease-docs-out ${on ? "fill-surface stroke-accent-fg" : "fill-canvas stroke-default"}`}
    />
  );
}

function Art({ selected }: { selected: string }) {
  const path = selected === "forward" ? PATH.forward : PATH.backward;
  let lit = 0;
  const delay = (on: boolean) => (on ? Math.min(240, 40 * lit++) : 0);
  return (
    <Canvas height={360}>
      <Label x={16} y={14} size={11} strong>
        MATERIAL LOTS
      </Label>
      <Label x={228} y={14} size={11} strong>
        FINISHED PARTS
      </Label>
      <Label x={452} y={14} size={11} strong>
        WHERE THEY ARE NOW
      </Label>
      {LOT_TO_SERIAL.map(([l, s]) => {
        const on = path.edges.has(`${l}>${s}`);
        return <Line key={`${l}${s}`} d={`M140 ${lotY(l)} L224 ${serialY(s)}`} accent={on} delay={delay(on)} />;
      })}
      {SERIAL_TO_PLACE.map(([s, p]) => {
        const on = path.edges.has(`${s}>${p}`);
        return <Line key={`${s}${p}`} d={`M332 ${serialY(s)} L448 ${placeY(p)}`} accent={on} arrow delay={delay(on)} />;
      })}
      {/* Static nodes (the two selectable ones are HTML buttons on top) */}
      {LOTS.filter(([l]) => l !== "ML-8815").map(([l, kind, y]) => (
        <g key={l}>
          <NodeBox x={16} y={y} w={124} h={48} on={path.nodes.has(l)} />
          <Label x={28} y={y + 8} size={10}>
            {kind}
          </Label>
          <Label x={28} y={y + 24} size={13} mono strong>
            {l}
          </Label>
        </g>
      ))}
      {SERIALS.filter(([s]) => s !== "BR8001").map(([s, y]) => (
        <g key={s}>
          <NodeBox x={228} y={y} w={104} h={32} on={path.nodes.has(s)} />
          <Label x={280} y={y + 9} size={13} mono anchor="middle" strong={path.nodes.has(s)}>
            {s}
          </Label>
        </g>
      ))}
      {PLACES.map(([id, name, y, Icon]) => (
        <g key={id}>
          <NodeBox x={452} y={y} w={176} h={48} on={path.nodes.has(id)} />
          <Icon x={466} y={y + 14} width={20} height={20} strokeWidth={1.5} className={path.nodes.has(id) ? "stroke-accent-fg" : "stroke-fg-muted"} />
          <Label x={496} y={y + 17} size={13} strong={path.nodes.has(id)}>
            {name}
          </Label>
        </g>
      ))}
      <rect x={16} y={304} width={616} height={40} rx={6} className="fill-canvas stroke-subtle" />
      <Label x={32} y={317} size={12} mono strong>
        {path.result}
      </Label>
    </Canvas>
  );
}

const lot = (
  <span className="flex w-full flex-col items-start px-3 text-left">
    <span className="text-[10px] leading-3 tracking-wide text-fg-muted">STEEL LOT</span>
    <span className="type-docs-code text-[13px]">ML-8815</span>
  </span>
);

export const genealogy: FigureDef = {
  label: "Trace directions",
  caption: "Figure 1 · Tracing the brackets backward from a part and forward from a lot",
  height: 360,
  parts: {
    backward: { x: 228, y: 40, w: 104, h: 32, content: <span className="type-docs-code text-[13px]">BR8001</span> },
    forward: { x: 16, y: 56, w: 124, h: 48, content: lot },
  },
  Art,
  lit: (selected) => (selected === "backward" ? ["forward"] : ["backward"]),
};

