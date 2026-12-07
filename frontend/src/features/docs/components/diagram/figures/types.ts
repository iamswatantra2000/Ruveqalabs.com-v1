import type { ComponentType, ReactNode } from "react";

/** One code-drawn figure. `parts` places the HTML part buttons (canvas px; the canvas is 648
 *  wide); `Art` draws everything else in SVG with Signal tokens and may react to the selection. */
export type FigureDef = {
  label: string;
  caption: string;
  height: number;
  parts: Record<string, { x: number; y: number; w: number; h: number; content: ReactNode }>;
  Art: ComponentType<{ selected: string }>;
  /** Other part buttons that sit on the selected part's path (genealogy-trace lights them). */
  lit?: (selected: string) => string[];
};
