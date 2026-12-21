"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState } from "react";

import { btn, Problem, Spin, Tag } from "@/features/ncr/flow-ui";
import { apiPut } from "@/lib/api/client";
import { ApiError, type SupplierHint } from "@/lib/api/types";

const OTHER = "\u0000other";
const NONE = "\u0000none";

/** "Did a supplier cause this?" (Figma 57:1135). The lots only suggest; the 8D's confirmed lot
 *  pre-selects its supplier, and a person decides. */
export function ChooseSupplier({ ncrId, back, hints, confirmedLots, current, parts }: { ncrId: string; back: string; hints: SupplierHint[]; confirmedLots: string[]; current: string | null; parts: number }) {
  const router = useRouter();
  const confirmed = hints.find((h) => h.lots.some((l) => confirmedLots.includes(l)))?.supplier ?? null;
  const known = current && hints.some((h) => h.supplier === current);
  const [pick, setPick] = useState<string | null>(current ? (known ? current : OTHER) : confirmed);
  const [other, setOther] = useState(current && !known ? current : "");
  const [busy, setBusy] = useState(false);
  const [problem, setProblem] = useState<string | null>(null);
  const code = pick === OTHER ? other.trim() : pick === NONE ? null : pick;
  async function save() {
    setBusy(true);
    setProblem(null);
    try {
      await apiPut(`/ncrs/${ncrId}/supplier`, { supplier_code: code });
      router.push(back);
      router.refresh();
    } catch (err) {
      setProblem(err instanceof ApiError ? err.message : "Something went wrong. Try again.");
      setBusy(false);
    }
  }
  const label = pick === NONE ? "Save: no supplier" : code ? `Mark ${code} as the cause` : "Mark as the cause";

  return (
    <div className="flex flex-col gap-8">
      <fieldset className="qi-card fl-list w-full max-w-[800px] overflow-hidden">
        <legend className="sr-only">Supplier</legend>
        {hints.map((h) => (
          <Choice key={h.supplier} value={h.supplier} pick={pick} setPick={setPick} sub={`${lotWords(h.lots)}, in ${h.parts} of ${parts} ${parts === 1 ? "part" : "parts"}`} tag={h.supplier === confirmed ? "Confirmed in the 8D" : undefined}>
            {h.supplier}
          </Choice>
        ))}
        <Choice value={OTHER} pick={pick} setPick={setPick}>
          Another supplier
        </Choice>
        {pick === OTHER && (
          <div className="px-6 pb-5 pl-[60px]">
            <input aria-label="Supplier code" value={other} onChange={(e) => setOther(e.target.value)} maxLength={64} autoFocus placeholder="SUP-…" className="pt-field type-body w-72" />
          </div>
        )}
        <Choice value={NONE} pick={pick} setPick={setPick}>
          No supplier caused this
        </Choice>
      </fieldset>
      <Problem text={problem} />
      <div className="flex items-center gap-3">
        <button type="button" className={btn.primary} onClick={() => void save()} disabled={busy || pick === null || (pick === OTHER && !other.trim()) || (pick === NONE && !current)}>
          <Spin on={busy} /> {label}
        </button>
        <Link href={back} className={btn.ghost}>
          Not now
        </Link>
      </div>
      <p className="type-body-sm text-fg-muted">
        {code ? `This counts the NCR in ${code}\u2019s PPM. You can change it until the NCR closes.` : "No supplier's PPM counts this NCR."}
      </p>
    </div>
  );
}

function lotWords(lots: string[]): string {
  const kind = lots.length === 1 ? "Lot" : "Lots";
  return lots.length <= 2 ? `${kind} ${lots.join(" and ")}` : `${kind} ${lots.slice(0, 2).join(", ")} and ${lots.length - 2} more`;
}

function Choice({ value, pick, setPick, sub, tag, children }: { value: string; pick: string | null; setPick: (v: string) => void; sub?: string; tag?: string; children: string }) {
  const on = pick === value;
  return (
    <label className={`flex min-h-[64px] cursor-pointer items-center gap-4 px-6 py-5 duration-fast ${on ? "bg-sunken" : "hover:bg-sunken"}`}>
      <input type="radio" name="supplier" checked={on} onChange={() => setPick(value)} className="size-5 shrink-0 accent-accent-bg" />
      <span className="flex min-w-0 flex-1 flex-col gap-1">
        <span className="type-body font-semibold text-fg-primary">{children}</span>
        {sub && <span className="type-body-sm text-fg-secondary">{sub}</span>}
      </span>
      {tag && <Tag>{tag}</Tag>}
    </label>
  );
}

