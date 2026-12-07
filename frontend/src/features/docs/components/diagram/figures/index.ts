import { eightD } from "./eight-d";
import { fishbone } from "./fishbone";
import { genealogy } from "./genealogy";
import { isa95 } from "./isa95";
import { ncrLifecycle } from "./ncr-lifecycle";
import type { FigureDef } from "./types";

export const FIGURES = {
  "8d-steps": eightD,
  "ncr-lifecycle": ncrLifecycle,
  fishbone,
  "genealogy-trace": genealogy,
  "isa95-levels": isa95,
} satisfies Record<string, FigureDef>;

export type FigureName = keyof typeof FIGURES;

export function hasFigure(name: string): name is FigureName {
  return name in FIGURES;
}
