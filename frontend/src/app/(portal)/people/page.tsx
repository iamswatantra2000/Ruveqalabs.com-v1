import { ChevronRight } from "lucide-react";
import type { Metadata } from "next";
import Link from "next/link";
import { redirect } from "next/navigation";

import { peopleAccess } from "@/features/admin/people/access";
import { PeopleList } from "@/features/admin/people/people-list";
import { noAccess } from "@/features/portal/no-access";
import { apiGet } from "@/lib/api/server";
import type { Me, People } from "@/lib/api/types";

export const metadata: Metadata = { title: "People and Employee IDs" };

/** Admin screen: everyone in the admin's plants and their sign-in Employee ID (ADR-012).
 *  One job: hand a person an ID, or replace a lost one. Quality and plant heads may look. */
export default async function Page() {
  const me = await apiGet<Me>("/auth/me");
  const access = peopleAccess(me);
  if (!access) redirect(noAccess("/users"));
  const people = await apiGet<People>("/users");

  return (
    <div className="flex flex-col gap-10">
      <header className="pt-rise flex flex-col gap-3">
        <nav aria-label="Breadcrumb">
          <ol className="flex items-center gap-1.5 type-body-sm text-fg-muted">
            <li>
              <Link href="/dashboard" className="-mx-1 rounded-[6px] px-1 duration-fast hover:text-fg-primary">
                Products
              </Link>
            </li>
            <li aria-hidden>
              <ChevronRight size={14} strokeWidth={1.75} />
            </li>
            <li aria-current="page" className="text-fg-secondary">
              People
            </li>
          </ol>
        </nav>
        <h1 className="pt-h1 text-fg-primary">People and Employee IDs</h1>
        <p className="max-w-2xl type-body text-fg-secondary">
          Each person signs in with their Employee ID. Issue one for someone new, or replace it if theirs is lost. A
          new ID is shown once, so hand it over straight away.
        </p>
      </header>
      <PeopleList initial={people.items} canIssue={access === "do"} meId={me.user.id} tz={me.plants[0]?.time_zone ?? "UTC"} />
    </div>
  );
}
