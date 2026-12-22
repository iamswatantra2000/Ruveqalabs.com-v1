import { Check, CircleHelp, CirclePause, CirclePlay, Cog, Gauge, Monitor, ScanBarcode, Send, type LucideIcon } from "lucide-react";

/** What each kind of step is, in one plain phrase. Told apart by picture and words, never colour. */
const KINDS: Record<string, { icon: LucideIcon; name: string }> = {
  scan: { icon: ScanBarcode, name: "Scan" },
  read: { icon: Gauge, name: "Read a value" },
  check: { icon: Check, name: "Check" },
  screen: { icon: Monitor, name: "Operator screen" },
  send: { icon: Send, name: "Send to the MES" },
  machine: { icon: Cog, name: "Start a machine" },
  hold: { icon: CirclePause, name: "Hold the station" },
  release: { icon: CirclePlay, name: "Release the station" },
};
const UNKNOWN = { icon: CircleHelp, name: "Not understood" };

export const kindName = (kind: string) => (KINDS[kind] ?? UNKNOWN).name;

export function KindIcon({ kind, size = 20 }: { kind: string; size?: number }) {
  const Icon = (KINDS[kind] ?? UNKNOWN).icon;
  return <Icon aria-hidden size={size} strokeWidth={1.75} className="shrink-0" />;
}
