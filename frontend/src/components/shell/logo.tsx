import Image from "next/image";
import Link from "next/link";

import logoDark from "../../../../design-system/signal/assets/Logos/ruveqalabs-horizontal-dark.svg";
import logoLight from "../../../../design-system/signal/assets/Logos/ruveqalabs-horizontal-light.svg";

/** Top-bar logo: horizontal, 132 px wide, the link to the product dashboard (Signal README ›
 *  Logo). The dark colourway shows in the dark theme, the light one everywhere else,
 *  including the floor view, which is always light. */
export function Logo({ href = "/dashboard" }: { href?: string }) {
  const size = { width: 132, height: Math.round((132 * 150) / 676) };
  return (
    <Link
      href={href}
      transitionTypes={["nav-back"]}
      aria-label="Ruveqalabs, all products"
      className="flex items-center rounded-button p-1 duration-fast hover:bg-sunken active:ring-1 active:ring-subtle"
    >
      <Image src={logoDark} alt="" {...size} priority unoptimized className="hidden dark:block in-data-[theme=floor]:hidden!" />
      <Image src={logoLight} alt="" {...size} priority unoptimized className="block dark:hidden in-data-[theme=floor]:block!" />
    </Link>
  );
}
