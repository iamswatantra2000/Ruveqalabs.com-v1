/** MDX component map for docs pages (owner: Nisha). The loader passes it to compileMDX.
 *  Keep the names: the .mdx files use them. Each entry server-renders readable HTML; only the
 *  leaves that need the browser are client components. */
import { Callout } from "./callout";
import { Diagram, Part } from "./diagram/diagram";
import { Next } from "./next-card";
import { Entry } from "./placeholders";
import { Playground } from "./playground/playground";
import { Option, Question, Quiz } from "./quiz/quiz";
import { Role, RoleTabs } from "./role-tabs";
import { Step, Steps } from "./steps";
import { Term } from "./term";
import { TryIt } from "./try-it";

/** The page shell renders <Feedback> under every page, so the tag in MDX is a no-op. */
function Feedback() {
  return null;
}

export const docsMdxComponents = {
  Callout,
  Term,
  Quiz,
  Question,
  Option,
  Steps,
  Step,
  TryIt,
  RoleTabs,
  Role,
  Diagram,
  Part,
  Playground,
  Feedback,
  Next,
  Entry,
};
