import { ChevronRight } from "lucide-react";
import type { Metadata } from "next";
import Link from "next/link";
import { notFound, redirect } from "next/navigation";
import { Suspense } from "react";

import { AddFile, Answer, Looking } from "@/features/ask/answer";
import { Chat } from "@/features/ask/chat";
import { QUESTIONS, readAddress } from "@/features/ask/questions";
import { AskCrumbs, AskForm, dataRange, Heading } from "@/features/ask/ui";
import { PageTransition } from "@/features/portal/page-transition";
import { noAccess } from "@/features/portal/no-access";
import { apiGet } from "@/lib/api/server";
import type { AskQuestion, AskStart, Me, Plant } from "@/lib/api/types";

export const metadata: Metadata = { title: "Traceability Q&A" };

type Search = Promise<Record<string, string | string[] | undefined>>;

/** Traceability Q&A (ADR-016). The address says where you are: nothing = the chat, `q` =
 *  its fields, `q` with its values = the answer. */
export default async function Page({ searchParams }: { searchParams: Search }) {
  const [me, params] = await Promise.all([apiGet<Me>("/auth/me"), searchParams]);
  const plants = me.plants.filter((p) => p.permissions.ask_mes === "do");
  if (!plants.length) redirect(noAccess("/ask"));
  const { plant: picked, question, asked } = readAddress(params);
  const plant = picked ? plants.find((p) => p.id === picked) : plants.length === 1 ? plants[0] : undefined;
  if (picked && !plant) notFound();
  return (
    <PageTransition>
      <div className="flex flex-col gap-10">
        <AskCrumbs question={plant && question} />
        {!plant ? (
          <WhichPlant company={me.tenant.name} plants={plants} />
        ) : asked ? (
          <Suspense key={`${plant.id} ${Object.values(asked).join(" ")}`} fallback={<Looking plant={plant} asked={asked} />}>
            <Answer plant={plant} asked={asked} />
          </Suspense>
        ) : (
          <Start plant={plant} person={me.user.id} question={question} />
        )}
      </div>
    </PageTransition>
  );
}

async function Start({ plant, person, question }: { plant: Plant; person: string; question?: AskQuestion }) {
  const s = await apiGet<AskStart>(`/ask?plant_id=${plant.id}`);
  const example = s.examples.find((x) => x.question === question);
  if (question && example) {
    // The newest day with a failure is filled in, so Find has something to show.
    const day = question === "failures" ? example.value : "";
    return (
      <>
        <Heading eyebrow={QUESTIONS[question].title} lead={QUESTIONS[question].which} />
        <AskForm plant={plant.id} question={question} example={example.value} defects={s.defects} asked={day ? { question, value: "", from: day, to: day } : undefined} focus />
      </>
    );
  }
  if (!s.examples.length) {
    return (
      <Heading eyebrow={dataRange(s)} lead="This plant has no records yet.">
        <AddFile plant={plant} />
      </Heading>
    );
  }
  return <Chat plant={plant.id} person={person} start={s} />;
}

function WhichPlant({ company, plants }: { company: string; plants: Plant[] }) {
  return (
    <>
      <Heading eyebrow={company} lead="Which plant?" />
      <ul className="qi-card fl-list pt-rise pt-rise-2">
        {plants.map((p) => (
          <li key={p.id}>
            <Row href={`/ask?plant=${p.id}`} title={p.name} detail={p.code} />
          </li>
        ))}
      </ul>
    </>
  );
}

function Row({ href, title, detail }: { href: string; title: string; detail: string }) {
  return (
    <Link href={href} transitionTypes={["nav-forward"]} className="flex min-h-[60px] items-center gap-4 px-8 duration-fast hover:bg-sunken">
      <span className="w-[440px] shrink-0 type-body-sm font-semibold text-fg-primary">{title}</span>
      <span className="min-w-0 flex-1 truncate type-body-sm text-fg-secondary">{detail}</span>
      <ChevronRight aria-hidden size={16} strokeWidth={2} className="text-fg-muted" />
    </Link>
  );
}
