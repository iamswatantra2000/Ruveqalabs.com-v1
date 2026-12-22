import { Lost } from "@/features/portal/lost";

export default function NotFound() {
  return <Lost back={{ href: "/studio", label: "Back to Studio" }} />;
}
