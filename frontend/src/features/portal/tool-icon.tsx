import { ChartBarDecreasing, ChartLine, ClipboardList, Gauge, ListChecks, MessagesSquare, ShieldCheck, Truck, Waypoints, Workflow, type LucideIcon } from "lucide-react";

import type { Section, ToolId } from "./catalog";

const TOOL: Record<ToolId, LucideIcon> = {
  "ncr-8d": ClipboardList,
  "trace-qa": MessagesSquare,
  "spc-drift": ChartLine,
  supplier: Truck,
  capability: Gauge,
  pareto: ChartBarDecreasing,
  pfmea: ListChecks,
  studio: Waypoints,
};
const SECTION: Record<Section["id"], LucideIcon> = { quality: ShieldCheck, mes: Workflow };

export function ToolIcon({ id, size = 22 }: { id: ToolId; size?: number }) {
  const Icon = TOOL[id];
  return <Icon aria-hidden size={size} strokeWidth={1.75} />;
}

export function SectionIcon({ id, size = 26 }: { id: Section["id"]; size?: number }) {
  const Icon = SECTION[id];
  return <Icon aria-hidden size={size} strokeWidth={1.75} />;
}
