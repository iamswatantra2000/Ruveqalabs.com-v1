import type { Metadata } from "next";
import Link from "next/link";

import { btn } from "@/features/ncr/flow-ui";
import { ChooseVersions } from "@/features/studio/compare-choose";
import { CompareResult } from "@/features/studio/compare-result";
import { StudioCrumbs } from "@/features/studio/crumbs";
import { apiGetOr404 } from "@/lib/api/server";
import type { StudioCompare, StudioStation } from "@/lib/api/types";

export const metadata: Metadata = { title: "Compare two versions" };

type Props = { params: Promise<{ id: string }>; searchParams: Promise<{ before?: string; after?: string; choose?: string }> };

/** Compare: choose two versions, then the result. The address holds both, so it can be shared. */
export default async function Page({ params, searchParams }: Props) {
  const [{ id }, { before, after, choose }] = await Promise.all([params, searchParams]);
  const path = `/studio/stations/${encodeURIComponent(id)}`;
  if (before && after && !choose) {
    const c = await apiGetOr404<StudioCompare>(`${path}/compare?before=${encodeURIComponent(before)}&after=${encodeURIComponent(after)}`);
    return (
      <div className="mx-auto flex max-w-[1312px] flex-col gap-6 px-8 pt-8 pb-20">
        <StudioCrumbs items={[{ label: `Line ${c.line}`, href: "/studio/lines" }, { label: `${c.code} ${c.name}`, href: path }, { label: "Compare" }]} />
        <CompareResult key={c.before.version.id + c.after.version.id} c={c} />
      </div>
    );
  }
  const st = await apiGetOr404<StudioStation>(path);
  return (
    <div className="mx-auto flex max-w-[680px] flex-col gap-8 px-8 pt-8 pb-20">
      <StudioCrumbs items={[{ label: `Line ${st.line}`, href: "/studio/lines" }, { label: `${st.code} ${st.name}`, href: path }, { label: "Compare" }]} />
      {st.versions.length > 1 ? (
        <>
          <h1 className="st-title text-fg-primary">Which versions should we compare?</h1>
          <ChooseVersions st={st} picked={{ before, after }} />
        </>
      ) : (
        <div className="flex flex-col items-start gap-5">
          <h1 className="st-title text-fg-primary">{st.name} has one version so far</h1>
          <p className="st-body text-fg-secondary">Load the file with the other version, older or newer. Then Studio shows what is different between them.</p>
          <Link href="/studio/load" className={btn.primary}>
            Load another version
          </Link>
        </div>
      )}
    </div>
  );
}
