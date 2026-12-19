import Link from "next/link";

import { type Asked, query } from "./questions";
import { Records } from "./records";
import { Retry } from "./retry";
import { AskForm, count, dataRange, Heading, label, ReadAs } from "./ui";
import { btn } from "@/features/ncr/flow-ui";
import { apiGet } from "@/lib/api/server";
import { ApiError, type AskAnswer, type AskDefect, type AskStart, type Plant } from "@/lib/api/types";

/** A question, answered: the sentence, how it splits up, and the records that prove it. */
export async function Answer({ plant, asked }: { plant: Plant; asked: Asked }) {
  let a: AskAnswer;
  let defects: AskDefect[] = [];
  try {
    const start = asked.question === "failures" ? apiGet<AskStart>(`/ask?plant_id=${plant.id}`) : undefined;
    [a, defects] = await Promise.all([apiGet<AskAnswer>(`/ask/answer?${query(plant.id, asked)}`), start?.then((s) => s.defects) ?? []]);
  } catch (err) {
    // Anything else, such as the redirect to sign-in, is not ours to catch.
    if (!(err instanceof ApiError || err instanceof TypeError)) throw err;
    return (
      <>
        <Question plant={plant.id} asked={asked} />
        <Heading eyebrow={plant.name} lead="The search didn’t finish.">
          <Retry />
        </Heading>
      </>
    );
  }
  const read = { ...asked, value: a.value };
  return (
    <>
      <Question plant={plant.id} asked={read} defects={defects} strong={a.status === "not_found"} />
      <Heading eyebrow={dataRange(a)} lead={a.lead} rest={a.rest}>
        {a.status === "no_records" && <AddFile plant={plant} />}
      </Heading>
      {a.group && (
        <section aria-labelledby="group" className="pt-rise pt-rise-2 flex flex-col gap-3">
          <h2 id="group" className={label}>
            {a.group.title}
          </h2>
          <dl className="qi-card fl-list">
            {a.group.rows.map((p) => (
              <div key={`${p.label} ${p.detail}`} className="flex min-h-14 items-center gap-4 px-8 type-body-sm">
                <dt className="w-70 shrink-0 font-semibold break-words text-fg-primary">{p.label}</dt>
                <dd className="w-40 shrink-0 font-mono text-fg-primary tnum">{count(p.pieces)}</dd>
                <dd className="text-fg-secondary">{p.detail}</dd>
              </div>
            ))}
          </dl>
        </section>
      )}
      {a.note && <p className="-mt-6 type-body-sm text-fg-secondary">{a.note}</p>}
      {a.tables.map((t) => (
        <Records key={`${t.title} ${Object.values(read).join(" ")}`} plant={plant.id} asked={read} table={t} timeZone={a.time_zone} />
      ))}
    </>
  );
}

function Question({ plant, asked, defects, strong = false }: { plant: string; asked: Asked; defects?: AskDefect[]; strong?: boolean }) {
  return (
    <div className="flex flex-col gap-3">
      <AskForm plant={plant} question={asked.question} asked={asked} defects={defects} strong={strong} />
      <ReadAs plant={plant} question={asked.question} />
    </div>
  );
}

export function AddFile({ plant }: { plant: Plant }) {
  if (plant.permissions.import_data !== "do") return null;
  return (
    <Link href="/imports" transitionTypes={["nav-forward"]} className={btn.primary}>
      Add a file
    </Link>
  );
}

export function Looking({ plant, asked }: { plant: Plant; asked: Asked }) {
  return (
    <>
      <Question plant={plant.id} asked={asked} />
      <div role="status" className="flex flex-col gap-10">
        <Heading eyebrow={plant.name} lead={asked.question === "failures" ? "Looking up failures." : `Looking up ${asked.value}.`} />
        <div aria-hidden className="qi-card fl-list">
          {[0, 1, 2].map((i) => (
            <div key={i} className="flex min-h-14 items-center gap-4 px-8">
              <span className="fl-skeleton h-3 w-44" />
              <span className="fl-skeleton h-3 w-20" />
              <span className="fl-skeleton h-3 w-64" />
            </div>
          ))}
        </div>
      </div>
    </>
  );
}
