"use client";

import { ChevronDown } from "lucide-react";
import { useId, useRef, useState, type KeyboardEvent } from "react";

import type { ColumnField } from "@/lib/api/types";

export const FIELD: Record<ColumnField, string> = {
  serial: "Serial number",
  made_lot: "Production lot",
  qty: "Pieces",
  part_no: "Part number",
  location: "Location",
  time: "Time",
  time_start: "Start time",
  clock: "Time of day",
  station: "Operation",
  machine: "Machine",
  line: "Line",
  operator: "Staff ID",
  tool: "Tool or mould",
  tool_out: "Tool taken out",
  tool_in: "Tool put in",
  lot: "Material lot",
  supplier: "Supplier",
  result: "Result",
  defect: "Defect",
  qty_checked: "Pieces checked",
  qty_failed: "Pieces failed",
  measurement: "Measurement",
  check_point: "Check point",
  remarks: "Remarks",
  ignore: "Not needed",
};
const GROUPS: [string, ColumnField[]][] = [
  ["Part", ["serial", "made_lot", "qty", "part_no", "location"]],
  ["When and where", ["time", "time_start", "clock", "station", "machine", "line", "operator"]],
  ["Made with", ["tool", "tool_out", "tool_in", "lot", "supplier"]],
  ["Quality", ["result", "defect", "qty_checked", "qty_failed", "measurement", "check_point", "remarks"]],
];
const WIDTH = 672;

/** What one column holds (Figma "Match/Select"). `used` fields belong to another column: they are
 *  quieter, and choosing one takes it over. `plain`: an already matched row, text and a chevron. */
export function FieldSelect({
  header,
  value,
  text,
  used,
  clock,
  plain,
  onPick,
}: {
  header: string;
  value: ColumnField | null;
  text?: string;
  used: Map<ColumnField, string>;
  clock: boolean;
  plain?: boolean;
  onPick: (field: ColumnField) => void;
}) {
  const id = useId();
  const button = useRef<HTMLButtonElement>(null);
  const menu = useRef<HTMLDivElement>(null);
  const [open, setOpen] = useState(false);

  function show() {
    const b = button.current;
    const m = menu.current;
    if (!b || !m) return;
    const r = b.getBoundingClientRect();
    const width = Math.min(WIDTH, window.innerWidth - 32);
    m.style.width = `${width}px`;
    // In line with the card it belongs to, so the menu never hangs past its edge.
    const edge = Math.min(b.closest(".qi-card")?.getBoundingClientRect().right ?? Infinity, window.innerWidth - 16);
    m.style.left = `${Math.max(16, Math.min(r.left, edge - width))}px`;
    m.showPopover();
    const below = r.bottom + 8;
    m.style.top = `${below + m.offsetHeight > window.innerHeight - 16 ? Math.max(16, r.top - 8 - m.offsetHeight) : below}px`;
    const options = [...m.querySelectorAll<HTMLButtonElement>("[role=option]")];
    (options.find((o) => o.ariaSelected === "true") ?? options[0])?.focus();
  }

  function pick(f: ColumnField) {
    menu.current?.hidePopover();
    onPick(f);
    button.current?.focus();
  }

  function keys(e: KeyboardEvent) {
    const options = [...(menu.current?.querySelectorAll<HTMLButtonElement>("[role=option]") ?? [])];
    const at = options.indexOf(document.activeElement as HTMLButtonElement);
    const to = { ArrowDown: at + 1, ArrowUp: at - 1, Home: 0, End: options.length - 1 }[e.key];
    if (to !== undefined) {
      e.preventDefault();
      options[(to + options.length) % options.length]?.focus();
    } else if (e.key === "Tab") menu.current?.hidePopover();
    else if (e.key.length === 1 && e.key !== " ") {
      const from = [...options.slice(at + 1), ...options.slice(0, at + 1)];
      from.find((o) => o.textContent?.toLowerCase().startsWith(e.key.toLowerCase()))?.focus();
    }
  }

  const option = (f: ColumnField, label: string) => (
    <button
      key={f}
      type="button"
      role="option"
      tabIndex={-1}
      aria-selected={value === f}
      aria-label={used.has(f) ? `${label}, now ${used.get(f)}` : label}
      title={used.has(f) ? `Now ${used.get(f)}` : undefined}
      onClick={() => pick(f)}
      className={`rounded-[8px] px-2.5 py-2 text-left type-body-sm duration-fast outline-none hover:bg-accent-subtle hover:text-accent-fg focus-visible:bg-accent-subtle focus-visible:text-accent-fg ${
        value === f ? "bg-accent-subtle text-accent-fg" : used.has(f) ? "text-fg-muted" : "text-fg-primary"
      }`}
    >
      {label}
    </button>
  );

  return (
    <>
      <button
        ref={button}
        type="button"
        aria-haspopup="listbox"
        aria-expanded={open}
        aria-controls={`${id}-m`}
        aria-label={`${header} holds: ${text ?? (value ? FIELD[value] : "choose")}`}
        onClick={show}
        className={
          plain
            ? "flex min-h-11 w-full items-center justify-between gap-3 rounded-[8px] text-left type-body-sm font-medium text-fg-primary duration-fast hover:text-accent-fg"
            : `pt-field flex items-center justify-between gap-3 text-left type-body-sm ${open ? "border-accent-fg" : ""}`
        }
      >
        <span className={`truncate ${value ? "" : "text-fg-muted"}`}>{text ?? (value ? FIELD[value] : "Choose")}</span>
        <ChevronDown aria-hidden size={16} strokeWidth={1.75} className="shrink-0 text-fg-secondary" />
      </button>
      <div
        ref={menu}
        id={`${id}-m`}
        popover="auto"
        role="listbox"
        aria-label={`What ${header} holds`}
        onToggle={(e) => setOpen(e.newState === "open")}
        onKeyDown={keys}
        className="fixed inset-auto m-0 max-h-[calc(100dvh-32px)] overflow-y-auto rounded-[14px] border border-default bg-raised p-4 text-fg-primary shadow-toast"
      >
        <div className="grid grid-cols-2 gap-x-2 gap-y-3 md:grid-cols-4">
          {GROUPS.map(([name, fields]) => (
            <div key={name} role="group" aria-label={name} className="flex flex-col">
              <span aria-hidden className="px-2.5 pb-1 type-caption text-fg-muted">
                {name}
              </span>
              {fields.filter((f) => f !== "clock" || clock).map((f) => option(f, FIELD[f]))}
            </div>
          ))}
        </div>
        <div className="mt-3 flex flex-col border-t border-subtle pt-3">{option("ignore", "Not needed. Leave this column out.")}</div>
      </div>
    </>
  );
}
