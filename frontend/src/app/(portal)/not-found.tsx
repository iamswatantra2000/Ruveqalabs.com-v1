import { Lost } from "@/features/portal/lost";

export default function NotFound() {
  return <Lost back={{ href: "/dashboard", label: "Go to your products" }} />;
}
