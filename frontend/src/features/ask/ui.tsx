/** Traceability Q&A (Figma page "Traceability Q&A", ADR-016): the shared parts of its screens. */
import Form from "next/form";
import Link from "next/link";
import type { ReactNode } from "react";

import { Crumbs, type Crumb } from "@/features/ncr/flow-ui";
import { type Asked, QUESTIONS } from "./questions";
import type { AskDefect, AskQuestion, AskStart } from "@/lib/api/types";
import { date, dayRange } from "@/lib/plant-time";

const ROOT: Crumb[] = [{ label: "Quality Intelligence", href: "/quality" }];

/** Same grouping as the sentence the backend writes: 180,000. */
export const count = (n: number) => n.toLocaleString("en-US");

export function AskCrumbs({ question }: { question?: AskQuestion }) {
  return <Crumbs root={ROOT} items={question ? [{ label: "Traceability Q&A", href: "/ask" }, { label: QUESTIONS[question].short }] : [{ label: "Traceability Q&A" }]} />;
}

export function dataRange(a: Pick<AskStart, "plant_name" | "time_zone" | "data_from" | "data_to">): string {
  if (!a.data_from || !a.data_to) return a.plant_name;
  const year = date(a.data_to, a.time_zone).split(" ").at(-1);
  return `${a.plant_name} · Data ${dayRange(a.data_from, a.data_to, a.time_zone)} ${year}`;
}

export function Heading({ eyebrow, lead, rest, children }: { eyebrow: string; lead: string; rest?: string | null; children?: ReactNode }) {
  return (
    <header className="pt-rise flex items-end justify-between gap-8">
      <div className="flex min-w-0 flex-1 flex-col gap-3">
        <p className="pt-eyebrow text-fg-muted">{eyebrow}</p>
        <h1 className="ask-title break-words text-fg-primary">
          {lead} {rest && <span className="text-fg-muted">{rest}</span>}
        </h1>
      </div>
      {children && <div className="flex shrink-0 items-center gap-3">{children}</div>}
    </header>
  );
}

type FormProps = {
  plant: string;
  question: AskQuestion;
  asked?: Asked;
  example?: string;
  defects?: AskDefect[];
  /** On its own page: take the focus. */
  focus?: boolean;
  /** Find is the main action here: nothing has been found yet. */
  strong?: boolean;
};

/** The question with its fields. It stays on top of the answer, so the next one needs no going
 *  back. A GET form: the address holds the question, so it can be shared and reloaded. */
export function AskForm({ plant, question, asked, example, defects = [], focus = false, strong = true }: FormProps) {
  const { field, days } = QUESTIONS[question];
  const value = asked?.value ?? "";
  const find = (
    <button type="submit" className={`pt-btn ${strong ? "pt-btn-primary" : "pt-btn-ghost"}`}>
      Find
    </button>
  );
  const dates = days && (
    <>
      <DayField name="from" text="From (optional)" value={asked?.from} />
      <DayField name="to" text="To (optional)" value={asked?.to} />
    </>
  );
  return (
    <Form key={`${value} ${asked?.from} ${asked?.to} ${defects.length}`} action="/ask" className="pt-rise flex flex-col gap-5">
      <input type="hidden" name="plant" value={plant} />
      <input type="hidden" name="q" value={question} />
      {question === "failures" ? (
        <div className="flex flex-wrap items-end gap-4">
          {dates}
          <Field text="Defect (optional)" wide>
            <select name="v" defaultValue={value} className="pt-field type-body">
              <option value="">Any defect</option>
              {value && !defects.some((d) => d.code === value) && <option value={value}>{value}</option>}
              {defects.map((d) => (
                <option key={d.code} value={d.code}>
                  {d.name ? `${d.name}, ${d.code}` : d.code}
                </option>
              ))}
            </select>
          </Field>
          {find}
        </div>
      ) : (
        <>
          <div className="ask-box" data-strong={strong || undefined}>
            <input name="v" aria-label={field} defaultValue={value} required maxLength={80} autoComplete="off" spellCheck={false} autoFocus={focus} placeholder={example ? `Like ${example}` : undefined} className="ask-input" />
            {find}
          </div>
          {dates && <div className="flex flex-wrap gap-4">{dates}</div>}
        </>
      )}
    </Form>
  );
}

function Field({ text, wide = false, children }: { text: string; wide?: boolean; children: ReactNode }) {
  return (
    <label className={`flex flex-col gap-2 type-body-sm font-medium text-fg-primary ${wide ? "w-72" : "w-52"}`}>
      {text}
      {children}
    </label>
  );
}

function DayField({ name, text, value }: { name: string; text: string; value?: string }) {
  return (
    <Field text={text}>
      <input type="date" name={name} defaultValue={value} min="1970-01-01" max="2999-12-31" className="pt-field type-body" />
    </Field>
  );
}

export function ReadAs({ plant, question }: { plant: string; question: AskQuestion }) {
  return (
    <p className="flex items-center gap-3 type-body-sm text-fg-muted">
      <span className="font-medium text-fg-primary">{QUESTIONS[question].title}</span>
      <Link href={`/ask?plant=${plant}`} transitionTypes={["nav-back"]} className="-my-3 py-3 font-medium text-accent-fg underline-offset-2 hover:underline">
        Change
      </Link>
    </p>
  );
}

export const label = "pt-eyebrow text-fg-muted";
