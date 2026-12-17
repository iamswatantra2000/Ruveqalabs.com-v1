"use client";

/** Find cause with no plant data: three questions, one at a time. What changed? Was it the cause?
 *  Why wasn't it caught? Nothing is ranked, because there is nothing to compare. */
import { ArrowRight } from "lucide-react";
import { useState, type ReactNode } from "react";

import { FactorRow, NewCause, useAct } from "./stages";
import { btn, Group, Spin } from "@/features/ncr/flow-ui";
import { StepPage } from "@/features/ncr/step-page";
import { DEFECTS, dateTime, fromLocal, toLocal } from "@/features/ncr/ui";
import { apiPost } from "@/lib/api/client";
import type { ChangeKind, Factor, NcrDetail, TypedChange } from "@/lib/api/types";

const KINDS: { id: ChangeKind; label: string; noun: string }[] = [
  { id: "tool", label: "Tool", noun: "tool" },
  { id: "material", label: "Material", noun: "material" },
  { id: "person", label: "Person", noun: "person" },
  { id: "method", label: "Method", noun: "method" },
  { id: "setting", label: "Machine setting", noun: "machine setting" },
  { id: "measurement", label: "Measurement", noun: "measurement" },
];
const LABEL = "flex min-w-0 flex-col gap-2 type-caption text-fg-secondary";

function Panel({ children }: { children: ReactNode }) {
  return <section className="qi-card pt-rise pt-rise-3 flex flex-col gap-6 p-8">{children}</section>;
}

export function FindCauseByHand({ ncr, canAct }: { ncr: NcrDetail; canAct: boolean }) {
  const { busy, problem, run } = useAct();
  const [skipped, setSkipped] = useState(false);
  const [adding, setAdding] = useState(false);
  const [draft, setDraft] = useState<TypedChange | null>(null);

  const live = ncr.status === "contained" && canAct;
  const factors = ncr.findings?.factors ?? [];
  const keys = new Set(factors.map((f) => f.key));
  const pending = ncr.changes.find((c) => !keys.has(`change:${c.id}`));
  const occurrence = factors.filter((f) => f.group === "occurrence");
  const escape = factors.filter((f) => f.group === "escape");
  const open = factors.some((f) => !f.decision);
  const confirmed = factors.filter((f) => f.decision === "confirmed");
  const known = occurrence.some((f) => f.decision !== "dismissed");

  const write = (
    <button type="button" className={btn.primary} disabled={!!busy || !!pending || open || confirmed.length === 0} onClick={() => void run("confirm", () => apiPost(`/ncrs/${ncr.id}/causes/confirm`), true)}>
      <Spin on={busy === "confirm"} /> Write the 8D <ArrowRight aria-hidden size={16} strokeWidth={2} className="pt-arrow" />
    </button>
  );
  const decide = (x: Factor, decision: string) => void run(`${x.id}-${decision}`, () => apiPost(`/ncrs/${ncr.id}/findings/${x.id}/decision`, { decision }));
  const list = (title: string, rows: Factor[]) =>
    rows.length > 0 && (
      <Group title={title}>
        <div className="qi-card fl-list">
          {rows.map((x) => (
            <FactorRow key={x.id} x={x} live={live} busy={!!busy} decide={decide} />
          ))}
        </div>
      </Group>
    );

  if (live && pending && !draft) {
    const defect = DEFECTS.find((d) => d.code === ncr.defect_code)?.name.toLowerCase();
    const noun = KINDS.find((k) => k.id === pending.kind)?.noun ?? "change";
    return (
      <StepPage ncr={ncr} shown={1} lead={`Did the new ${noun} cause the ${defect && !defect.includes(" ") ? defect : "defect"}?`} rest="One line is enough." problem={problem}>
        <IsItTheCause tz={ncr.time_zone}
          key={pending.id}
          change={pending}
          busy={busy}
          onFix={() => void run("fix", () => apiPost(`/ncrs/${ncr.id}/changes/${pending.id}/withdraw`)).then((ok) => ok && setDraft(pending))}
          onAnswer={(cause, why) => void run(cause ? "yes" : "no", () => apiPost(`/ncrs/${ncr.id}/changes/${pending.id}/decision`, { cause, why }))}
        />
      </StepPage>
    );
  }

  if (live && (!known || draft)) {
    return (
      <StepPage ncr={ncr} shown={1} lead="What changed before the first bad part?" rest="Pick one." problem={problem} actions={write}>
        {adding ? (
          <NewCause ncrId={ncr.id} onDone={() => setAdding(false)} />
        ) : (
          <>
            <WhatChanged tz={ncr.time_zone}
              key={draft?.id ?? "new"}
              from={draft}
              busy={busy === "change"}
              onAdd={(body) => void run("change", () => apiPost(`/ncrs/${ncr.id}/changes`, body)).then((ok) => ok && setDraft(null))}
            />
            <button type="button" className={`${btn.ghostSm} self-start`} onClick={() => setAdding(true)}>
              Nothing changed? Add a cause yourself
            </button>
          </>
        )}
        {list("Already looked at", occurrence)}
      </StepPage>
    );
  }

  if (live && escape.length === 0 && !skipped) {
    return (
      <StepPage ncr={ncr} shown={1} lead="Why wasn't it caught?" rest="Last question." problem={problem}>
        <WhyNotCaught busy={busy === "escape"} onSkip={() => setSkipped(true)} onSave={(body) => void run("escape", () => apiPost(`/ncrs/${ncr.id}/findings/causes`, { group: "escape", ...body }))} />
      </StepPage>
    );
  }

  return (
    <StepPage
      ncr={ncr}
      shown={1}
      lead={confirmed.length ? "The cause is clear." : "No cause yet."}
      rest={!live ? (confirmed.length ? undefined : "A quality engineer finds it.") : open ? "Confirm or dismiss the open one." : "You can write the 8D."}
      problem={problem}
      actions={live && write}
    >
      {list("Why it happened", occurrence)}
      {list("Why it wasn't caught", escape)}
      {live &&
        (adding ? (
          <NewCause ncrId={ncr.id} onDone={() => setAdding(false)} />
        ) : (
          <button type="button" className={`${btn.ghostSm} self-start`} onClick={() => setAdding(true)}>
            Add a cause yourself
          </button>
        ))}
    </StepPage>
  );
}

function WhatChanged({ from, tz, busy, onAdd }: { tz: string; from: TypedChange | null; busy: boolean; onAdd: (body: Record<string, string | null>) => void }) {
  const [kind, setKind] = useState<ChangeKind | null>(from?.kind ?? null);
  const [at, setAt] = useState(toLocal(from?.started_at ?? null, tz));
  const [before, setBefore] = useState(from?.before ?? "");
  const [after, setAfter] = useState(from?.after ?? "");
  const [machine, setMachine] = useState(from?.equipment_id ?? "");
  const [proof, setProof] = useState(from?.reference ?? "");
  const [more, setMore] = useState(Boolean(from?.equipment_id || from?.reference));
  const ready = kind && at && after.trim();
  return (
    <Panel>
      <div role="group" aria-label="What changed" className="flex flex-wrap gap-2.5">
        {KINDS.map((k) => (
          <button
            key={k.id}
            type="button"
            aria-pressed={kind === k.id}
            onClick={() => setKind(k.id)}
            className="h-12 rounded-full border border-default bg-surface px-5 type-body-sm font-medium text-fg-primary duration-fast hover:border-strong aria-pressed:border-accent-fg aria-pressed:bg-accent-subtle aria-pressed:text-accent-fg"
          >
            {k.label}
          </button>
        ))}
      </div>
      {kind && (
        <form
          className="flex flex-col gap-6"
          onSubmit={(e) => {
            e.preventDefault();
            if (ready) onAdd({ kind, started_at: fromLocal(at, false, tz), before: before.trim() || null, after, equipment_id: machine.trim() || null, reference: proof.trim() || null });
          }}
        >
          <div className="grid gap-5 sm:grid-cols-3">
            <label className={LABEL}>
              When
              <input type="datetime-local" autoFocus value={at} onChange={(e) => setAt(e.target.value)} className="pt-field type-body" />
            </label>
            <label className={LABEL}>
              Before
              <input value={before} maxLength={120} onChange={(e) => setBefore(e.target.value)} className="pt-field type-body" />
            </label>
            <label className={LABEL}>
              After
              <input value={after} maxLength={120} onChange={(e) => setAfter(e.target.value)} className="pt-field type-body" />
            </label>
            {more && (
              <>
                <label className={LABEL}>
                  Machine
                  <input value={machine} maxLength={120} onChange={(e) => setMachine(e.target.value)} className="pt-field type-body" />
                </label>
                <label className={`${LABEL} sm:col-span-2`}>
                  Proof
                  <input value={proof} maxLength={120} onChange={(e) => setProof(e.target.value)} placeholder="e.g. Work order 4471" className="pt-field type-body" />
                </label>
              </>
            )}
          </div>
          <div className="flex items-center justify-between gap-4">
            {more ? (
              <span />
            ) : (
              <button type="button" className="min-h-11 type-body-sm font-medium text-accent-fg hover:underline" onClick={() => setMore(true)}>
                + Machine or proof (optional)
              </button>
            )}
            <button type="submit" className={btn.primarySm} disabled={busy || !ready}>
              <Spin on={busy} /> Add this change
            </button>
          </div>
        </form>
      )}
    </Panel>
  );
}

function IsItTheCause({ change: c, tz, busy, onFix, onAnswer }: { change: TypedChange; tz: string; busy: string | null; onFix: () => void; onAnswer: (cause: boolean, why: string) => void }) {
  const [why, setWhy] = useState("");
  const name = KINDS.find((k) => k.id === c.kind)?.label ?? "Change";
  return (
    <Panel>
      <div className="flex items-start justify-between gap-6">
        <div className="flex min-w-0 flex-col gap-1">
          <h2 className="fl-h3 break-words text-fg-primary">
            {name} {c.before ? `${c.before} → ${c.after}` : c.after}
            {c.equipment_id ? ` on ${c.equipment_id}` : ""}
          </h2>
          <p className="type-body-sm text-fg-muted">{[dateTime(c.started_at, tz), c.reference].filter(Boolean).join(" · ")}</p>
        </div>
        <button type="button" className="min-h-11 shrink-0 type-body-sm font-medium text-accent-fg hover:underline disabled:opacity-60" onClick={onFix} disabled={!!busy}>
          Fix this entry
        </button>
      </div>
      <label className={LABEL}>
        How do you know?
        <textarea autoFocus rows={2} value={why} maxLength={1000} onChange={(e) => setWhy(e.target.value)} className="pt-field type-body" />
      </label>
      <div className="flex justify-end gap-3">
        <button type="button" className={btn.ghostSm} disabled={!!busy} onClick={() => onAnswer(false, why)}>
          <Spin on={busy === "no"} /> Not the cause
        </button>
        <button type="button" className={btn.primarySm} disabled={!!busy || why.trim().length < 5} onClick={() => onAnswer(true, why)}>
          <Spin on={busy === "yes"} /> Yes, it&apos;s the cause
        </button>
      </div>
    </Panel>
  );
}

/** One answer box. Its first sentence names the cause, the rest explains it. */
function WhyNotCaught({ busy, onSkip, onSave }: { busy: boolean; onSkip: () => void; onSave: (body: { label: string; why: string }) => void }) {
  const [text, setText] = useState("");
  function save() {
    const answer = text.trim().replace(/\s+/g, " ");
    const [, first = answer, rest = ""] = /^(.{3,200}?[.!?])\s+(.+)$/.exec(answer) ?? [];
    // A first sentence too long for a heading stays whole in the explanation.
    if (first.length > 200) onSave({ label: "It wasn't checked", why: answer });
    else onSave({ label: first.replace(/\.$/, ""), why: rest });
  }
  return (
    <Panel>
      <textarea aria-label="Why wasn't it caught?" autoFocus rows={2} value={text} maxLength={1000} onChange={(e) => setText(e.target.value)} className="pt-field type-body" />
      <div className="flex justify-end gap-3">
        <button type="button" className={btn.ghostSm} disabled={busy} onClick={onSkip}>
          Skip for now
        </button>
        <button type="button" className={btn.primarySm} disabled={busy || text.trim().length < 5} onClick={save}>
          <Spin on={busy} /> Save
        </button>
      </div>
    </Panel>
  );
}
