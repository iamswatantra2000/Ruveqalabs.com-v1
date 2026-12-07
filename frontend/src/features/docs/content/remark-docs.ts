import GithubSlugger from "github-slugger";
import type { Heading as MdHeading, Nodes, Paragraph, Parent, Root, RootContent } from "mdast";
import { visit } from "unist-util-visit";

import type { CalloutType, Heading } from "./types";

/** What the plugin reads out of a page while compiling it (the loader passes a fresh one per page). */
export type DocsCollect = { headings: Heading[]; goal?: string };

type Options = { collect: DocsCollect; showTodo: boolean };

const CALLOUT = /^\s*\[!(NOTE|TIP|WARNING|AI|TODO)\]\s*/;

function textOf(node: Nodes): string {
  if ("value" in node && typeof node.value === "string") return node.value;
  if ("children" in node) return (node.children as Nodes[]).map(textOf).join("");
  return "";
}

/** One remark pass for docs pages:
 *  1. drops the first `# H1` (the page header renders the title from frontmatter);
 *  2. lifts the "**Goal:** … · **Time:** …" line out of the body into `collect.goal`;
 *  3. gives every h2/h3 a stable id (github-slugger) and lists them for the TOC;
 *  4. turns GitHub-style callouts (`> [!NOTE] …`) into `<Callout type="note">` MDX elements;
 *     `[!TODO]` becomes `<Callout type="todo">` in dev and is removed when `showTodo` is false. */
export function remarkDocs({ collect, showTodo }: Options) {
  return (tree: Root) => {
    const slugger = new GithubSlugger();

    // 1 + 2: page title and goal line, only at the top level.
    const h1 = tree.children.findIndex((n) => n.type === "heading" && n.depth === 1);
    if (h1 !== -1) tree.children.splice(h1, 1);
    const goalIdx = tree.children.findIndex(
      (n) => n.type === "paragraph" && /^Goal:/.test(textOf(n).trim()),
    );
    if (goalIdx !== -1) {
      const text = textOf(tree.children[goalIdx] as Paragraph).trim();
      collect.goal = text
        .replace(/^Goal:\s*/, "")
        .replace(/\s*·\s*Time:.*$/s, "")
        .trim();
      tree.children.splice(goalIdx, 1);
    }

    // 3: heading ids.
    visit(tree, "heading", (node: MdHeading) => {
      if (node.depth !== 2 && node.depth !== 3) return;
      const text = textOf(node).trim();
      const id = slugger.slug(text);
      node.data = { ...node.data, hProperties: { ...(node.data?.hProperties ?? {}), id } };
      collect.headings.push({ depth: node.depth, text, id });
    });

    // 4: callouts. Walk parents so a blockquote can be replaced (or removed) in place.
    visit(tree, (node: Nodes) => {
      if (!("children" in node)) return;
      const parent = node as Parent;
      for (let i = parent.children.length - 1; i >= 0; i--) {
        const child = parent.children[i] as RootContent;
        if (child.type !== "blockquote") continue;
        const first = child.children[0];
        if (first?.type !== "paragraph") continue;
        const lead = first.children[0];
        if (lead?.type !== "text") continue;
        const match = CALLOUT.exec(lead.value);
        if (!match?.[1]) continue;
        const type = match[1].toLowerCase() as CalloutType;
        if (type === "todo" && !showTodo) {
          parent.children.splice(i, 1);
          continue;
        }
        lead.value = lead.value.slice(match[0].length);
        if (!lead.value) first.children.shift();
        if (first.children.length === 0) child.children.shift();
        // An MDX JSX flow element; mdast's types don't know it, MDX does.
        const element = {
          type: "mdxJsxFlowElement",
          name: "Callout",
          attributes: [{ type: "mdxJsxAttribute", name: "type", value: type }],
          children: child.children,
        };
        parent.children.splice(i, 1, element as unknown as RootContent);
      }
    });
  };
}
