import { Canvas, Line } from "./svg";
import type { FigureDef } from "./types";

const BONES: [string, string, number, "top" | "bottom"][] = [
  ["people", "People", 48, "top"],
  ["machine", "Machine", 188, "top"],
  ["material", "Material", 328, "top"],
  ["method", "Method", 48, "bottom"],
  ["measurement", "Measurement", 188, "bottom"],
  ["environment", "Environment", 328, "bottom"],
];

function Art() {
  return (
    <Canvas height={320}>
      <Line d="M36 160 H497" arrow />
      {BONES.map(([id, , x, side]) => {
        const y0 = side === "top" ? 72 : 248;
        const t1 = side === "top" ? 101 : 219;
        const t2 = side === "top" ? 130 : 190;
        const at = (y: number) => x + 52 + ((y - y0) / (160 - y0)) * 70;
        return (
          <g key={id}>
            <Line d={`M${x + 52} ${y0} L${x + 122} 160`} />
            <Line d={`M${at(t1)} ${t1} H${at(t1) - 36}`} />
            <Line d={`M${at(t2)} ${t2} H${at(t2) - 36}`} />
          </g>
        );
      })}
    </Canvas>
  );
}

export const fishbone: FigureDef = {
  label: "Fishbone categories",
  caption: "Figure 1 · Fishbone for the cracked brackets: six categories of possible cause",
  height: 320,
  parts: {
    ...Object.fromEntries(
      BONES.map(([id, word, x, side]) => [
        id,
        { x, y: side === "top" ? 36 : 252, w: 104, h: 32, content: <span className="type-docs-small">{word}</span> },
      ]),
    ),
    head: {
      x: 502,
      y: 124,
      w: 128,
      h: 72,
      content: (
        <span className="flex flex-col items-start px-3 text-left">
          <span className="type-label text-fg-muted">Problem</span>
          <span className="type-docs-small">Cracks on</span>
          <span className="type-docs-code">BRK-220</span>
        </span>
      ),
    },
  },
  Art,
};
