"use client";

/** An NCR with no plant data (Figma page "8D with no plant data"): the rows a person types, and
 *  Contain built from them. */
import { X } from "lucide-react";
import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { useState, type ClipboardEvent } from "react";

import { btn, ByHand, Group, Spin } from "./flow-ui";
import { StepPage } from "./step-page";
import { num } from "./ui";
import { apiPost } from "@/lib/api/client";
import { ApiError, type ListedPlace, type NcrDetail, type UnitKind } from "@/lib/api/types";

export type LotRow = { number: string; pieces: string };

export const emptyLot: LotRow = { number: "", pieces: "" };
const digits = (v: string) => v.replace(/\D/g, "").slice(0, 9);
export const same = (a: string, b: string) => a.trim().toUpperCase() === b.trim().toUpperCase();

/** Rows a person has started; a blank last row is not a mistake. */
export const filled = (rows: LotRow[]) => rows.filter((r) => r.number.trim() || r.pieces);
export const total = (rows: { pieces: string }[]) => rows.reduce((sum, r) => sum + Number(r.pieces || 0), 0);

export function lotsReady(rows: LotRow[]): boolean {
  const used = filled(rows);
  return used.length > 0 && used.every((r, i) => r.number.trim() && Number(r.pieces) > 0 && !used.slice(0, i).some((x) => same(x.number, r.number)));
}

/** A column copied from a spreadsheet: one row per line, with the pieces next to it if copied. */
function pasted(e: ClipboardEvent<HTMLInputElement>): LotRow[] | null {
  const lines = e.clipboardData.getData("text").split(/\r?\n/).map((l) => l.trim()).filter(Boolean);
  if (lines.length < 2) return null;
  e.preventDefault();
  return lines.slice(0, 500).map((l) => {
    const [number = "", pieces = ""] = l.split("\t");
    return { number: number.trim(), pieces: digits(pieces) };
  });
}

/** Whole pieces, grouped ("5,000") unless the person is typing in it. */
function Pieces({ value, label, invalid, onChange }: { value: string; label: string; invalid?: boolean; onChange: (v: string) => void }) {
  const [typing, setTyping] = useState(false);
  return (
    <input
      inputMode="numeric"
      aria-label={label}
      aria-invalid={invalid || undefined}
      value={typing || !value ? value : num(Number(value))}
      onFocus={() => setTyping(true)}
      onBlur={() => setTyping(false)}
      onChange={(e) => onChange(digits(e.target.value))}
      className="pt-field tnum"
    />
  );
}

function Remove({ label, onClick }: { label: string; onClick: () => void }) {
  return (
    <button type="button" aria-label={label} onClick={onClick} className="grid size-11 place-items-center rounded-full text-fg-secondary duration-fast hover:bg-sunken hover:text-fg-primary">
      <X aria-hidden size={18} strokeWidth={1.75} />
    </button>
  );
}

const HEAD = "type-caption text-fg-secondary";

/** Raise an NCR, affected lots: the number on the label and how many pieces came back. */
export function LotRows({ rows, onChange }: { rows: LotRow[]; onChange: (rows: LotRow[]) => void }) {
  const grid = "grid grid-cols-[minmax(0,1fr)_180px_44px] items-center gap-4";
  const put = (i: number, patch: Partial<LotRow>) => onChange(rows.map((r, n) => (n === i ? { ...r, ...patch } : r)));
  return (
    <div className="flex flex-col gap-3">
      <div aria-hidden className={`${grid} ${HEAD}`}>
        <span>Lot number</span>
        <span>Pieces returned</span>
      </div>
      {rows.map((r, i) => {
        const repeat = Boolean(r.number.trim()) && rows.slice(0, i).some((x) => same(x.number, r.number));
        return (
          <div key={i} className="flex flex-col gap-1.5">
            <div className={grid}>
              <input
                aria-label={`Lot number, row ${i + 1}`}
                aria-invalid={repeat || undefined}
                value={r.number}
                maxLength={64}
                autoFocus={i === rows.length - 1}
                onPaste={(e) => {
                  const more = pasted(e);
                  if (more) onChange([...rows.slice(0, i), ...more, ...rows.slice(i + 1)]);
                }}
                onChange={(e) => put(i, { number: e.target.value })}
                className="pt-field font-mono"
              />
              <Pieces value={r.pieces} label={`Pieces returned, row ${i + 1}`} onChange={(pieces) => put(i, { pieces })} />
              {rows.length > 1 && <Remove label={`Remove row ${i + 1}`} onClick={() => onChange(rows.filter((_, n) => n !== i))} />}
            </div>
            {repeat && <p className="type-body-sm text-danger-fg">{r.number.trim().toUpperCase()} is already in the list.</p>}
          </div>
        );
      })}
      <button type="button" className={`${btn.ghostSm} mt-2 self-start`} onClick={() => onChange([...rows, emptyLot])}>
        Add another lot
      </button>
    </div>
  );
}

/* ---- Contain ------------------------------------------------------------------------------- */

type Row = LotRow & { place: ListedPlace; /** It came back from the customer, so it stays. */ fixed?: boolean };
const PLACES: [ListedPlace, string][] = [
  ["stock", "In stock"],
  ["customer", "At the customer"],
  ["scrapped", "Scrapped"],
];

export const unitWord = (kind: UnitKind, n: number) => (kind === "lot" ? (n === 1 ? "lot" : "lots") : n === 1 ? "part" : "parts");
export const pieceWord = (kind: UnitKind, n: number) => (kind === "lot" ? (n === 1 ? "piece" : "pieces") : n === 1 ? "part" : "parts");

/** Contain with no plant data: the person lists what could be bad. What came back is already
 *  there and can't be removed, so a known bad lot is never left out. */
export function ListParts({ ncr, canRaise, canBlock }: { ncr: NcrDetail; canRaise: boolean; canBlock: boolean }) {
  const router = useRouter();
  const pathname = usePathname();
  const lot = ncr.unit_kind === "lot";
  const [rows, setRows] = useState<Row[]>(() => ncr.units.map((u) => ({ number: u.number, pieces: lot ? "" : "1", place: "stock", fixed: true })));
  const [reason, setReason] = useState("");
  const [busy, setBusy] = useState(false);
  const [problem, setProblem] = useState<string | null>(null);

  const put = (i: number, patch: Partial<Row>) => setRows((all) => all.map((r, n) => (n === i ? { ...r, ...patch } : r)));
  const used = rows.filter((r) => r.number.trim() || (lot && r.pieces));
  const sum = total(used);
  const ready = used.length > 0 && used.every((r) => r.number.trim() && Number(r.pieces) > 0) && reason.trim().length >= 5;
  const grid = `grid ${lot ? "grid-cols-[minmax(0,1fr)_180px_230px_44px]" : "grid-cols-[minmax(0,1fr)_230px_44px]"} items-center gap-4`;
  const first = ncr.units[0]?.number;
  const name = lot ? "Lot number" : "Serial number";

  async function block() {
    setBusy(true);
    setProblem(null);
    try {
      await apiPost(`/ncrs/${ncr.id}/containment`, {
        listed: { units: used.map((r) => ({ number: r.number, pieces: Number(r.pieces), place: r.place })), reason },
      });
      router.replace(`${pathname}?step=0`);
      router.refresh();
    } catch (err) {
      setBusy(false);
      setProblem(err instanceof ApiError ? err.message : "Something went wrong. Try again.");
    }
  }

  return (
    <StepPage
      ncr={ncr}
      shown={0}
      lead={`Which ${unitWord(ncr.unit_kind, 2)} could be bad?`}
      rest={ncr.units.length === 1 ? `${first} is already here.` : `The ${num(ncr.units.length)} returned ones are already here.`}
      problem={problem}
      actions={
        canBlock && (
          <button type="button" className={btn.primary} onClick={() => void block()} disabled={busy || !ready}>
            <Spin on={busy} /> Block {sum ? `${num(sum)} ` : ""}
            {pieceWord(ncr.unit_kind, sum)}
          </button>
        )
      }
    >
      {canBlock ? (
        <fieldset disabled={busy} className="qi-card pt-rise pt-rise-3 flex flex-col gap-6 p-8">
          <legend className="sr-only">The {unitWord(ncr.unit_kind, 2)} to block</legend>
          <div className="flex flex-col gap-3">
            <div aria-hidden className={`${grid} ${HEAD}`}>
              <span>{name}</span>
              {lot && <span>Pieces</span>}
              <span>Where they are</span>
            </div>
            {rows.map((r, i) => (
              <div key={i} className={grid}>
                <input
                  aria-label={`${name}, row ${i + 1}`}
                  value={r.number}
                  readOnly={r.fixed}
                  maxLength={64}
                  autoFocus={!r.fixed && i === rows.length - 1}
                  onPaste={(e) => {
                    const more = r.fixed ? null : pasted(e);
                    if (more) setRows([...rows.slice(0, i), ...more.map((m) => ({ number: m.number, pieces: lot ? m.pieces : "1", place: r.place })), ...rows.slice(i + 1)]);
                  }}
                  onChange={(e) => put(i, { number: e.target.value })}
                  className="pt-field font-mono"
                />
                {lot && <Pieces value={r.pieces} label={`Pieces, row ${i + 1}`} onChange={(pieces) => put(i, { pieces })} />}
                <select aria-label={`Where they are, row ${i + 1}`} value={r.place} onChange={(e) => put(i, { place: e.target.value as ListedPlace })} className="pt-field">
                  {PLACES.map(([value, label]) => (
                    <option key={value} value={value}>
                      {label}
                    </option>
                  ))}
                </select>
                {!r.fixed && <Remove label={`Remove row ${i + 1}`} onClick={() => setRows(rows.filter((_, n) => n !== i))} />}
              </div>
            ))}
            <button type="button" className={`${btn.ghostSm} mt-2 self-start`} onClick={() => setRows([...rows, { ...emptyLot, pieces: lot ? "" : "1", place: "stock" }])}>
              Add another {unitWord(ncr.unit_kind, 1)}
            </button>
          </div>
          <label className={`flex flex-col gap-2 border-t border-subtle pt-6 ${HEAD}`}>
            Why these {unitWord(ncr.unit_kind, 2)}?
            <textarea value={reason} onChange={(e) => setReason(e.target.value)} rows={2} maxLength={500} className="pt-field type-body" />
          </label>
        </fieldset>
      ) : (
        <p className="type-body text-fg-muted">A quality engineer, quality head or plant head blocks the {unitWord(ncr.unit_kind, 2)}.</p>
      )}
      {canRaise && (
        <Link href={`/ncrs/${ncr.id}/edit`} transitionTypes={["nav-forward"]} className={`${btn.ghostSm} self-start`}>
          Change the complaint or {unitWord(ncr.unit_kind, 2)}
        </Link>
      )}
    </StepPage>
  );
}

/** The tasks a typed list created, in one column. */
export function ListedTasks({ who, children }: { who?: string; children: React.ReactNode }) {
  return (
    <div className="pt-rise pt-rise-3 flex flex-col items-start gap-5">
      {children && (
        <div className="w-full">
          <Group title="Containment tasks">{children}</Group>
        </div>
      )}
      <ByHand who={who} />
    </div>
  );
}
