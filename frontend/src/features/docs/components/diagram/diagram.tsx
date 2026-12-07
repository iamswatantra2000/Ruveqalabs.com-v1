import { Children, isValidElement, type ReactElement, type ReactNode } from "react";

import { DiagramClient } from "./diagram-client";
import { hasFigure } from "./figures";

/** <Diagram name> / <Part id title> (Docs/Diagram 74:1100, Diagrams & Playgrounds 62:2).
 *  Server wrapper: reads the parts out of the MDX, server-renders each part's text, and hands
 *  them to the client figure. Without JS (or for an unknown name) the parts are a plain list. */
type PartProps = { id: string; title: string; children?: ReactNode };

/** Marker: read by the parent, renders nothing itself. */
export const Part: (props: PartProps) => ReactNode = () => null;

export function Diagram({ name, children }: { name?: string; children?: ReactNode }) {
  const parts = Children.toArray(children)
    .filter((c): c is ReactElement<PartProps> => isValidElement(c) && c.type === Part)
    .map((p) => ({ id: p.props.id, title: p.props.title, body: p.props.children }));
  return <DiagramClient name={name && hasFigure(name) ? name : undefined} parts={parts} />;
}
