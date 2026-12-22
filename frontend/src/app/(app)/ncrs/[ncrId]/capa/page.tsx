import { redirect } from "next/navigation";

/** Every step of an NCR is on its one page; this older address leads there. */
export default async function Page({ params }: { params: Promise<{ ncrId: string }> }) {
  redirect(`/ncrs/${encodeURIComponent((await params).ncrId)}`);
}
