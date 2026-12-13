import { redirect } from "next/navigation";

/** Users and their Employee IDs live on the portal's People screen. */
export default function Page() {
  redirect("/people");
}
