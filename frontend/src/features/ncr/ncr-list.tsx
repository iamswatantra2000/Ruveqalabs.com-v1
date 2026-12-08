import { Inbox, Plus } from "lucide-react";
import Link from "next/link";

import { StatusChip } from "./status-chip";
import type { Ncr } from "@/lib/api/types";

const DATE = new Intl.DateTimeFormat("en-IN", {
  day: "numeric",
  month: "short",
  hour: "2-digit",
  minute: "2-digit",
  hour12: false,
  timeZone: "Asia/Kolkata",
});

type Props = {
  ncrs: Ncr[];
  limit: number;
  plants: string[];
  canRaise: boolean;
};

/** Header, "New NCR" (only for people who can raise one), then the table or the empty state. */
export function NcrListView({ ncrs, limit, plants, canRaise }: Props) {
  const count = ncrs.length === 1 ? "1 NCR" : `${ncrs.length} NCRs`;

  const newButton = canRaise && (
    <Link
      href="/ncrs/new"
      className="flex h-control-md items-center gap-1.5 rounded-button bg-accent-bg px-[14px] type-body font-semibold whitespace-nowrap text-fg-on-accent duration-fast hover:bg-accent-hover"
    >
      <Plus aria-hidden size={16} strokeWidth={2} />
      New NCR
    </Link>
  );

  return (
    <div className="flex flex-col gap-5">
      <div className="flex items-end justify-between gap-4">
        <div>
          <p className="type-label text-fg-muted">NCRs</p>
          <h1 className="type-title-1 text-fg-primary">NCRs</h1>
          <p className="mt-1 type-body-sm text-fg-secondary">
            {plants.join(", ")} · {ncrs.length ? count : "no NCRs yet"}
          </p>
        </div>
        {ncrs.length > 0 && newButton}
      </div>

      {ncrs.length === 0 ? (
        <section className="flex flex-col items-center gap-2 rounded-card border border-subtle bg-surface px-6 py-14 text-center">
          <span className="flex size-10 items-center justify-center rounded-button bg-sunken text-fg-secondary">
            <Inbox aria-hidden size={20} strokeWidth={1.5} />
          </span>
          <h2 className="type-title-3 text-fg-primary">No NCRs yet</h2>
          <p className="max-w-md type-body-sm text-fg-secondary">
            {canRaise
              ? "Raise the first one from a customer complaint or an internal finding."
              : "NCRs raised in your plant will show here. Your role can view them, not raise them."}
          </p>
          <div className="mt-2 flex items-center gap-2">
            {newButton}
            <Link
              href="/imports"
              className="flex h-control-md items-center rounded-button px-[14px] type-body font-semibold text-fg-primary duration-fast hover:bg-sunken"
            >
              Import data
            </Link>
          </div>
        </section>
      ) : (
        <div className="overflow-x-auto rounded-card border border-subtle bg-surface">
          <table className="w-full border-collapse text-left">
            <caption className="sr-only">NCRs, newest first</caption>
            <thead>
              <tr className="border-b border-subtle">
                {["NCR", "Title", "Complaint", "Line", "Status", "Created"].map(
                  (h, i) => (
                    <th
                      key={h}
                      scope="col"
                      className={`px-3 py-2 type-label text-fg-muted ${
                        i === 5 ? "text-right" : ""
                      }`}
                    >
                      {h}
                    </th>
                  )
                )}
              </tr>
            </thead>
            <tbody>
              {ncrs.map((n) => (
                <tr
                  key={n.id}
                  className="border-b border-subtle duration-fast last:border-b-0 hover:bg-sunken"
                >
                  <td className="px-3 py-2.5 whitespace-nowrap">
                    <Link
                      href={`/ncrs/${n.id}`}
                      className="type-id text-fg-primary hover:text-accent-fg hover:underline"
                    >
                      {n.number}
                    </Link>
                  </td>
                  <td className="px-3 py-2.5 type-body-sm text-fg-primary">
                    {n.title}
                    {n.returned > 0 && (
                      <span className="text-fg-muted">
                        {" "}
                        · {n.returned} affected
                      </span>
                    )}
                  </td>
                  <td className="px-3 py-2.5 font-mono type-body-sm whitespace-nowrap text-fg-secondary">
                    {n.complaint_ref ?? "—"}
                  </td>
                  <td className="px-3 py-2.5 type-body-sm whitespace-nowrap text-fg-secondary">
                    {n.plant_code}
                    {n.line ? ` · ${n.line}` : ""}
                  </td>
                  <td className="px-3 py-2.5">
                    <StatusChip status={n.status} />
                  </td>
                  <td className="px-3 py-2.5 text-right type-body-sm whitespace-nowrap text-fg-secondary tnum">
                    <time dateTime={n.created_at}>
                      {DATE.format(new Date(n.created_at))}
                    </time>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
      {ncrs.length > 0 && (
        <p className="type-caption text-fg-muted">
          {ncrs.length >= limit
            ? `Showing the newest ${limit} NCRs`
            : `Showing all ${count}`}
        </p>
      )}
    </div>
  );
}
