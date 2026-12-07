import { Children, isValidElement, type ReactElement, type ReactNode } from "react";

import { RoleTabsClient } from "./role-tabs-client";

/** <RoleTabs> / <Role name> (Docs/RoleTabs 73:1020). Server wrapper: collects the roles and
 *  server-renders each panel's content; the client turns them into APG tabs. */
type RoleProps = { name: string; children?: ReactNode };

/** Marker: read by the parent, renders nothing itself. */
export const Role: (props: RoleProps) => ReactNode = () => null;

export function RoleTabs({ children }: { children?: ReactNode }) {
  const roles = Children.toArray(children)
    .filter((c): c is ReactElement<RoleProps> => isValidElement(c) && c.type === Role)
    .map((r) => ({ name: r.props.name, body: r.props.children }));
  return <RoleTabsClient roles={roles} />;
}
