import { Children, isValidElement, type ReactElement, type ReactNode } from "react";

import { StepsClient } from "./steps-client";

/** <Steps id> / <Step title> (Docs/Steps 73:999, Docs/Step 73:998). Server wrapper: reads the
 *  steps out of the MDX children; the client renders the list (plain numbered list without JS)
 *  and adds the Done boxes and the progress header once hydrated. */
type StepProps = { title: string; children?: ReactNode };

/** Marker: read by the parent, renders nothing itself. */
export const Step: (props: StepProps) => ReactNode = () => null;

export function Steps({ id, children }: { id?: string; children?: ReactNode }) {
  const steps = Children.toArray(children)
    .filter((c): c is ReactElement<StepProps> => isValidElement(c) && c.type === Step)
    .map((s) => ({ title: s.props.title, body: s.props.children }));
  // Steps without an id still remember ticks, keyed on their titles (stable while the page is unchanged).
  const key = id ?? `steps-${steps.map((s) => s.title).join("|").slice(0, 80)}`;
  return <StepsClient id={key} steps={steps} />;
}
