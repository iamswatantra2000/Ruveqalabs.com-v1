import type { Metadata } from "next";

import { NcrListView } from "@/features/ncr/ncr-list";
import { apiGet } from "@/lib/api/server";
import type { Me, NcrList } from "@/lib/api/types";

export const metadata: Metadata = { title: "NCRs" };

/** S08 NCR list (Figma 13:1151, empty 13:1649), with complaint and line from Slice 2. */
export default async function Page() {
  const [me, list] = await Promise.all([apiGet<Me>("/auth/me"), apiGet<NcrList>("/ncrs")]);
  // Whether this user may raise an NCR somewhere; the API checks again on create.
  const canRaise = me.plants.some((p) => p.permissions.raise_ncr === "do");
  return <NcrListView ncrs={list.items} limit={list.limit} plants={me.plants.map((p) => p.name)} canRaise={canRaise} />;
}
