import { redirect } from "next/navigation";

// "/" goes to the role home. Sign-in routing arrives with T0.10.
export default function Page() {
  redirect("/home");
}
