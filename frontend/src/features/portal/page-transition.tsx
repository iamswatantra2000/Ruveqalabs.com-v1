import { ViewTransition } from "react";

/** Wraps content so links tagged `nav-forward` / `nav-back` slide it in and out
 *  (styles/portal.css). Put it in each page.tsx: between pages of one layout, only the page
 *  is inserted and removed. Also around each route group's layout (outside any DOM node): a
 *  move between groups (portal → 8D app) replaces the whole layout, and React only animates a
 *  <ViewTransition> that no inserted or removed DOM node sits above. */
export function PageTransition({ children }: { children: React.ReactNode }) {
  const dir = {
    "nav-forward": "nav-forward",
    "nav-back": "nav-back",
    default: "none",
  };
  return (
    <ViewTransition enter={dir} exit={dir} default="none">
      {children}
    </ViewTransition>
  );
}

/** A shared element that morphs between pages (same `name` on both). */
export function Shared({
  name,
  children,
}: {
  name: string;
  children: React.ReactNode;
}) {
  return (
    <ViewTransition name={name} share="morph" default="none">
      {children}
    </ViewTransition>
  );
}
