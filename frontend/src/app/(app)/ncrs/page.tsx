import type { Metadata } from "next";

import { NcrListView } from "@/features/ncr/ncr-list";
import { apiGet } from "@/lib/api/server";
import type { Me, NcrList } from "@/lib/api/types";

export const metadata: Metadata = { title: "NCRs" };

/** S08 NCR list (Figma 13:1151, empty 13:1649), cut to the columns the API has in Slice 0. */
export default async function Page() {
  const [me, list] = await Promise.all([apiGet<Me>("/auth/me"), apiGet<NcrList>("/ncrs")]);
  // Plants where this user may raise an NCR; the API checks again on create.
  const raisePlants = me.plants.filter((p) => p.permissions.raise_ncr === "do").map(({ id, code, name }) => ({ id, code, name }));
  return <NcrListView ncrs={list.items} limit={list.limit} plants={me.plants.map((p) => p.name)} raisePlants={raisePlants} />;
}
