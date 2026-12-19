/** What the 8D says, for the approver and the printable report (Figma 10a, 12). No hooks, so
 *  the report page renders it on the server. */
import { Download } from "lucide-react";

import { PhotoGrid } from "./photo-grid";
import { WhyList } from "./why-list";
import { TABLE_LABEL } from "@/features/imports/format";
import { btn, ByHand, Source, Tag, type Tone } from "@/features/ncr/flow-ui";
import type { CapaAction, NcrDetail, Section } from "@/lib/api/types";

export const SECTION_TITLES: Record<string, string> = {
  D1: "Team",
  D2: "Problem",
  D3: "Containment",
  D4: "Root cause",
  D5: "Corrective actions",
  D6: "Implement and verify",
  D7: "Prevent recurrence",
  D8: "Close and recognise",
};

export const SOURCE: Record<string, { label: string; tone: Tone }> = {
  ai: { label: "AI draft", tone: "ai" },
  ai_edited: { label: "AI draft, edited", tone: "ai" },
  person: { label: "Written by a person", tone: "neutral" },
  code: { label: "From containment", tone: "info" },
  actions: { label: "From the actions list", tone: "info" },
};

const DATE = new Intl.DateTimeFormat("en-IN", { day: "numeric", month: "short", timeZone: "UTC" });
/** "20 Dec" from a plain date. */
export const dueDay = (d: string) => DATE.format(new Date(`${d}T00:00:00Z`));

export function KindTag({ kind }: { kind: CapaAction["kind"] }) {
  return <Tag tone={kind === "corrective" ? "info" : "neutral"}>{kind === "corrective" ? "Corrective" : "Preventive"}</Tag>;
}

export function sectionOf(ncr: NcrDetail, id: string): Section | undefined {
  return (ncr.report ?? {})[id as keyof NonNullable<NcrDetail["report"]>];
}

/** The codes a section's sentences cite, with what each one is. */
export function Sources({ section }: { section: Section }) {
  const list = Object.entries(section.sources ?? {});
  if (!list.length) return null;
  return (
    <details className="type-body-sm text-fg-secondary print:hidden">
      <summary className="inline-flex min-h-11 cursor-pointer items-center font-medium text-accent-fg hover:underline">
        See the {list.length} source{list.length === 1 ? "" : "s"}
      </summary>
      <ul className="mt-1 flex flex-col gap-2.5">
        {list.map(([code, text]) => (
          <li key={code} className="flex items-start gap-3">
            <Source>{code}</Source>
            <span className="min-w-0 pt-0.5">{text}</span>
          </li>
        ))}
      </ul>
    </details>
  );
}

/** "8D at a glance": what a reader needs if they read nothing else (same box as the PDF). */
export function Glance({ ncr }: { ncr: NcrDetail }) {
  const confirmed = (ncr.findings?.factors ?? []).filter((f) => f.decision === "confirmed");
  const of = (group: string) => confirmed.filter((f) => f.group === group);
  const cites = (group: string) =>
    of(group)
      .flatMap((f) => f.evidence)
      .slice(0, 3)
      .map((e) => `${(TABLE_LABEL[e.table] ?? e.table)} · row ${e.source_row}`);
  const d4 = sectionOf(ncr, "D4");
  // Where the accepted 5-Why ends, when no confirmed factor says it (same rule as the PDF).
  const lastWhy = (part: string) => (d4?.accepted ? d4.whys?.filter((w) => w.part === part).at(-1)?.because : undefined);
  const done = ncr.actions.filter((a) => a.status === "done").length;
  const d2 = sectionOf(ncr, "D2")?.text?.split(". ").slice(0, 2).join(". ");
  const rows: { k: string; v?: string; cites?: string[] }[] = [
    { k: "Problem", v: d2 ? (d2.endsWith(".") ? d2 : `${d2}.`) : undefined },
    { k: "Contained", v: sectionOf(ncr, "D3")?.text },
    { k: "Why it happened", v: of("occurrence").map((f) => f.label).join("; ") || lastWhy("occurrence"), cites: cites("occurrence") },
    { k: "Why it wasn't caught", v: of("escape").map((f) => f.label).join("; ") || lastWhy("escape"), cites: cites("escape") },
    { k: "Fixes", v: ncr.actions.length ? `${done} of ${ncr.actions.length} done` : undefined },
  ];
  return (
    <dl aria-label="8D at a glance" className="qi-card fl-list">
      {rows.map(({ k, v, cites: c }) => (
        <div key={k} className="grid gap-x-8 gap-y-1.5 px-7 py-5 sm:grid-cols-[150px_minmax(0,1fr)]">
          <dt className="type-body text-fg-muted">{k}</dt>
          <dd className={`flex min-w-0 flex-col gap-2.5 type-body ${v ? "text-fg-primary" : "text-fg-muted"}`}>
            {v ?? "Not yet"}
            {c && c.length > 0 && (
              <span className="flex flex-wrap gap-2">
                {c.map((x) => (
                  <Source key={x}>{x}</Source>
                ))}
              </span>
            )}
          </dd>
        </div>
      ))}
    </dl>
  );
}

/** One section as the customer reads it. */
export function ReportSection({ ncr, id }: { ncr: NcrDetail; id: string }) {
  const s = sectionOf(ncr, id);
  const typed = s?.text ? ncr.entered_by[id] : undefined;
  // "From containment" would say the same as the by-hand mark.
  const src = s && s.source !== "person" && !(typed !== undefined && s.source === "code") ? SOURCE[s.source] : null;
  return (
    <section aria-labelledby={`r-${id}`} className="flex flex-col gap-3">
      <h2 id={`r-${id}`} className="flex flex-wrap items-center gap-3 fl-h3 text-fg-primary">
        <span className="font-mono text-[12.5px] font-normal text-fg-muted">{id}</span>
        {SECTION_TITLES[id]}
        {src && <Tag tone={src.tone}>{src.label}</Tag>}
      </h2>
      {s?.text ? <p className="max-w-[72ch] whitespace-pre-line type-body text-fg-secondary">{s.body ?? s.text}</p> : <p className="type-body text-fg-muted">Not written.</p>}
      {s && <WhyList section={s} />}
      <PhotoGrid ncr={ncr} section={id} />
      {typed !== undefined && <ByHand who={typed} />}
      {s && <Sources section={s} />}
    </section>
  );
}

/** The 8D as a PDF file, built by the API (same layout the customer gets). A plain link, so the
 *  browser downloads it with the session cookie. */
export function PdfLink(props: { id: string; primary?: boolean; small?: boolean }) {
  return <FileLink {...props} file="report.pdf" label="Download PDF" />;
}

/** The same 8D as an editable Word file, to change something before it goes out. */
export function WordLink(props: { id: string; small?: boolean }) {
  return <FileLink {...props} file="report.docx" label="Word" />;
}

/** The 8D in a customer-style Word form, every box filled from the record. */
export function FormLink(props: { id: string; small?: boolean }) {
  return <FileLink {...props} file="customer-form.docx" label="Customer form" />;
}

function FileLink({ id, file, label, primary = false, small = false }: { id: string; file: string; label: string; primary?: boolean; small?: boolean }) {
  return (
    <a href={`/api/ncrs/${id}/${file}`} download className={`${primary ? btn.primary : small ? btn.ghostSm : btn.ghost} print:hidden`}>
      <Download aria-hidden size={16} strokeWidth={2} />
      {label}
    </a>
  );
}
