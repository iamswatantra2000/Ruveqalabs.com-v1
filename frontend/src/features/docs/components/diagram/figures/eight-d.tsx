import { Canvas, Label, Line } from "./svg";
import type { FigureDef } from "./types";

const TOP = [
  ["d0", 34, "Plan"],
  ["d1", 110, "Team"],
  ["d2", 186, "Describe"],
  ["d4", 262, "Find cause"],
  ["d5", 338, "Choose fix"],
  ["d6", 414, "Implement"],
  ["d7", 490, "Prevent"],
  ["d8", 566, "Thank team"],
] as const;

const box = (id: string) => ({ w: 48, h: 48, content: <span className="type-docs-code text-[13px]">{id.toUpperCase()}</span> });

function Art() {
  return (
    <Canvas height={320}>
      {/* Group brackets */}
      <Line d="M34 50 V44 H234 V50" />
      <Label x={34} y={29} size={13}>
        UNDERSTAND
      </Label>
      <Line d="M262 50 V44 H614 V50" />
      <Label x={262} y={29} size={13}>
        SOLVE AND PREVENT
      </Label>
      {/* Arrows between the top-row boxes */}
      {TOP.slice(0, -1).map(([id, x], i) => {
        const next = TOP[i + 1];
        return next ? <Line key={id} d={`M${x + 50} 88 H${next[1] - 4}`} arrow /> : null;
      })}
      {TOP.map(([id, x, label]) => (
        <Label key={id} x={x + 24} y={124} anchor="middle" size={13}>
          {label}
        </Label>
      ))}
      {/* D3 branches off after D2 and runs alongside D4–D6 */}
      <Line d="M248 88 V200 H258" arrow />
      <Label x={258} y={236} size={13}>
        Contain
      </Label>
      <Line d="M314 196 H438" dashed />
      <Label x={446} y={189} size={13}>
        runs alongside D4–D6
      </Label>
      <Line d="M262 262 V256 H438 V262" />
      <Label x={262} y={272} size={13}>
        PROTECT THE CUSTOMER
      </Label>
    </Canvas>
  );
}

export const eightD: FigureDef = {
  label: "The eight disciplines",
  caption: "Figure 1 · The eight disciplines, D0 to D8",
  height: 320,
  parts: {
    ...Object.fromEntries(TOP.map(([id, x]) => [id, { x, y: 64, ...box(id) }])),
    d3: { x: 262, y: 176, ...box("d3") },
  },
  Art,
};
