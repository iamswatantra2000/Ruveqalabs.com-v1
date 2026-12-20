import type { AskQuestion } from "@/lib/api/types";
import { dayMonth } from "@/lib/plant-time";

type Question = {
  title: string;
  /** In the breadcrumb. */
  short: string;
  /** On its button in the chat. */
  pick: string;
  /** Above its field. */
  which: string;
  field: string;
  /** Its answer can be kept to some days. */
  days: boolean;
};

/** The six fixed questions (ADR-016), in the order they are listed. */
export const QUESTIONS: Record<AskQuestion, Question> = {
  lot_used: { title: "Where did a material lot go?", short: "Material lot", pick: "Where did a lot go?", which: "Which lot?", field: "Material lot number", days: false },
  history: { title: "What is the history of a part or lot?", short: "Part or lot", pick: "History of a part", which: "Which part or lot?", field: "Part or lot number", days: false },
  tool_parts: { title: "Which parts ran on a tool?", short: "Tool", pick: "Parts from a tool", which: "Which tool?", field: "Tool number", days: true },
  tool_changes: { title: "When was a tool changed?", short: "Tool changes", pick: "Tool changes", which: "Which station or machine?", field: "Station or machine", days: false },
  failures: { title: "Which parts failed, and for what?", short: "Failures", pick: "Failed parts", which: "Which days?", field: "Defect", days: true },
  dispatch: { title: "What was on a dispatch note?", short: "Dispatch note", pick: "Dispatch note", which: "Which dispatch note?", field: "Dispatch note number", days: false },
};

/** One question with its values, as the address holds them. `value`: the number, or the defect. */
export type Asked = { question: AskQuestion; value: string; from: string; to: string };

type Params = Record<string, string | string[] | undefined>;
const one = (v: string | string[] | undefined) => (Array.isArray(v) ? v[0] : v)?.trim().slice(0, 80) ?? "";
const day = (v: string) => (/^(19[7-9]\d|2\d{3})-\d\d-\d\d$/.test(v) && !Number.isNaN(Date.parse(v)) ? v : "");

/** `question`: the one picked. `asked`: set once it has been sent with its values. */
export function readAddress(params: Params): { plant: string; question?: AskQuestion; asked?: Asked } {
  const plant = one(params.plant);
  const q = one(params.q);
  if (!Object.hasOwn(QUESTIONS, q)) return { plant };
  const question = q as AskQuestion;
  const { days } = QUESTIONS[question];
  const asked = { question, value: one(params.v), from: days ? day(one(params.from)) : "", to: days ? day(one(params.to)) : "" };
  // Any day and any defect is a question too, so for failures it counts that the form was sent.
  const sent = question === "failures" ? params.v !== undefined : asked.value !== "";
  return { plant, question, asked: sent ? asked : undefined };
}

/** The same question for the API. */
export function query(plant: string, a: Asked, offset?: number): URLSearchParams {
  const q = new URLSearchParams({ plant_id: plant, question: a.question, value: a.value });
  if (a.from) q.set("from", a.from);
  if (a.to) q.set("to", a.to);
  if (offset !== undefined) q.set("offset", String(offset));
  return q;
}

/** The days a question is kept to, in words. */
export function daysOf({ from, to }: Asked): string {
  if (from && to) return from === to ? `on ${dayMonth(from)}` : `from ${dayMonth(from)} to ${dayMonth(to)}`;
  return from ? `since ${dayMonth(from)}` : to ? `up to ${dayMonth(to)}` : "";
}

/** A picked question in words, as a person would have typed it. */
export function say(a: Asked, defect = a.value): string {
  const when = daysOf(a) && ` ${daysOf(a)}`;
  switch (a.question) {
    case "lot_used":
      return `Where did ${a.value} go?`;
    case "history":
      return `What happened to ${a.value}?`;
    case "tool_parts":
      return `Which parts ran on ${a.value}${when}?`;
    case "tool_changes":
      return `When was the tool changed at ${a.value}?`;
    case "dispatch":
      return `What was on ${a.value}?`;
    case "failures":
      return defect ? `Which parts failed for ${defect}${when}?` : `Which parts failed${when}?`;
  }
}
