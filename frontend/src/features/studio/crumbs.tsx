import { Crumbs, type Crumb } from "@/features/ncr/flow-ui";

/** Where a Studio page sits: its section, Studio, then the page. Never another section. */
export function StudioCrumbs({ items = [] }: { items?: Crumb[] }) {
  return <Crumbs root={[{ label: "MES Intelligence", href: "/mes" }, { label: "Rlabs Studio", href: "/studio" }]} items={items} />;
}
