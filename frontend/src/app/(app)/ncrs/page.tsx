import type { Metadata } from "next";

import { NcrListView } from "@/features/ncr/ncr-list";
import { TABS, whoFrom, type TabId } from "@/features/ncr/queue";
import { apiGet } from "@/lib/api/server";
import type { Me, NcrList } from "@/lib/api/types";

export const metadata: Metadata = { title: "NCRs" };

type Props = { searchParams: Promise<{ tab?: string; q?: string; peek?: string }> };

/** S08 NCR list v2 (Figma 22:1188, peek 23:1346, caught up 23:1702). `?tab=`, `?q=` (top-bar
 *  search) and `?peek=` make every view shareable. */
export default async function Page({ searchParams }: Props) {
  const [{ tab, q, peek }, me, list] = await Promise.all([searchParams, apiGet<Me>("/auth/me"), apiGet<NcrList>("/ncrs")]);
  // Whether this user may raise an NCR somewhere; the API checks again on create.
  const canRaise = me.plants.some((p) => p.permissions.raise_ncr === "do");
  const tabId: TabId = TABS.find((t) => t.id === tab)?.id ?? (q ? "all" : "me");
  return (
    <NcrListView
      ncrs={list.items}
      limit={list.limit}
      plants={me.plants.map((p) => p.name)}
      canRaise={canRaise}
      tab={tabId}
      q={q ?? ""}
      peek={peek ?? null}
      who={whoFrom(me)}
    />
  );
}
