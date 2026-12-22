/** MDX component map for docs pages (owner: Nisha). The loader passes it to compileMDX.
 *  Keep the names: the .mdx files use them. Each entry server-renders readable HTML; only the
 *  leaves that need the browser are client components. */
import { Callout } from "./callout";
import { Diagram, Part } from "./diagram/diagram";
import { Figure } from "./figure";
import { Help } from "./help";
import { NcrPicture } from "./ncr-picture";
import { Entry } from "./placeholders";
import { RaiseNcrPicture } from "./raise-ncr-picture";
import { Term } from "./term";

/** The page shell renders <Feedback> under every page, so the tag in MDX is a no-op. */
function Feedback() {
  return null;
}

export const docsMdxComponents = {
  Callout,
  Term,
  Diagram,
  Part,
  Figure,
  Feedback,
  Entry,
  Help,
  NcrPicture,
  RaiseNcrPicture,
};
