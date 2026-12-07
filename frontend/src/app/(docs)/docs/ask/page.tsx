import { AskView, type AskState } from "@/features/docs/ask/ask-view";

export const metadata = { title: "Ask the docs" };

type Props = { searchParams: Promise<Record<string, string | string[] | undefined>> };

const STATES: AskState[] = ["streaming", "answered", "not-covered", "error", "rate-limited"];

/** D12 Ask the docs. Answers come from POST /api/docs/ask (Claude, docs pages only; needs ANTHROPIC_API_KEY). `?q=` carries the question
 *  from the ⌘K Ask row; `?state=` shows the designed states with sample data, labelled. */
export default async function AskPage({ searchParams }: Props) {
  const sp = await searchParams;
  const q = typeof sp.q === "string" ? sp.q : "";
  const state = STATES.find((s) => s === sp.state);
  return <AskView key={`${q}-${state ?? ""}`} initialQuestion={q} state={state} />;
}
