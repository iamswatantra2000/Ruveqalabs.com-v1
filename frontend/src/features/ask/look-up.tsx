"use client";

import { type FormEvent, useState } from "react";

import { type Asked, QUESTIONS, say } from "./questions";
import { btn } from "@/features/ncr/flow-ui";
import type { AskQuestion, AskStart } from "@/lib/api/types";

type Props = { asked: Asked; start: AskStart; busy: boolean; onLook: (text: string, asked: Asked) => void };

/** One question with its values, to change in place or to ask without typing a sentence. */
export function LookUp({ asked, start, busy, onLook }: Props) {
  const [question, setQuestion] = useState<AskQuestion>(asked.question);
  const { field, days } = QUESTIONS[question];
  const same = question === asked.question;
  const like = start.examples.find((x) => x.question === question)?.value;

  function look(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    const typed = new FormData(e.currentTarget);
    const get = (k: string) => String(typed.get(k) ?? "").trim();
    const next = { question, value: get("value"), from: get("from"), to: get("to") };
    onLook(say(next, start.defects.find((d) => d.code === next.value)?.name ?? next.value), next);
  }
  return (
    <form onSubmit={look} className="flex flex-col gap-2.5">
      <select aria-label="Question" value={question} onChange={(e) => setQuestion(e.target.value as AskQuestion)} className="pt-field agent-field">
        {start.examples.map((x) => (
          <option key={x.question} value={x.question}>
            {QUESTIONS[x.question].title}
          </option>
        ))}
      </select>
      {question === "failures" ? (
        <select key="defect" name="value" aria-label="Defect" defaultValue={same ? asked.value : ""} className="pt-field agent-field">
          <option value="">Any defect</option>
          {start.defects.map((d) => (
            <option key={d.code} value={d.code}>
              {d.name ?? d.code}
            </option>
          ))}
        </select>
      ) : (
        <input key={question} name="value" aria-label={field} defaultValue={same ? asked.value : ""} placeholder={like && `Like ${like}`} required maxLength={80} autoComplete="off" spellCheck={false} autoFocus className="pt-field agent-field font-mono" />
      )}
      {days && (
        <div className="grid grid-cols-2 gap-2.5">
          {(["from", "to"] as const).map((k) => (
            <label key={k} className="flex min-w-0 flex-col gap-1 type-caption text-fg-secondary">
              {k === "from" ? "From (optional)" : "To (optional)"}
              <input type="date" name={k} defaultValue={same ? asked[k] : ""} min="1970-01-01" max="2999-12-31" className="pt-field agent-field" />
            </label>
          ))}
        </div>
      )}
      <button type="submit" disabled={busy} className={`${btn.primary} justify-center`}>
        Look up
      </button>
    </form>
  );
}
